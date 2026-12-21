// UNO Studio V34 — connexion Google + sauvegarde privée des projets dans Cloud Firestore.
// La session Firebase est partagée par le bouton de compte, Mes projets et Enregistrer.

import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";

import {
  getAuth,
  GoogleAuthProvider,
  onAuthStateChanged,
  setPersistence,
  browserLocalPersistence,
  signInWithPopup,
  getRedirectResult,
  signOut
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

import {
  getFirestore,
  collection,
  doc,
  getDoc,
  getDocs,
  serverTimestamp,
  query,
  orderBy,
  limit,
  writeBatch
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-firestore.js";

const firebaseConfig = {
  apiKey: "AIzaSyAdVAL1f_aIxFkNrzQn4Qxp43aRyEQOCZQ",
  authDomain: "uno-studio.firebaseapp.com",
  projectId: "uno-studio",
  storageBucket: "uno-studio.firebasestorage.app",
  messagingSenderId: "190778208413",
  appId: "1:190778208413:web:273412210eb5aaa7bda474",
  measurementId: "G-6QNHLQYJ6Q"
};

const app = initializeApp(firebaseConfig, "uno-studio-web-auth");
const auth = getAuth(app);
const db = getFirestore(app);

const provider = new GoogleAuthProvider();
provider.setCustomParameters({ prompt: "select_account" });

const $ = (id) => document.getElementById(id);

const button = $("btn-google-auth");
const icon = $("google-auth-icon");
const avatar = $("google-auth-avatar");
const menu = $("google-auth-menu");
const menuAvatar = $("google-auth-menu-avatar");
const initial = $("google-auth-initial");
const name = $("google-auth-name");
const email = $("google-auth-email");
const switchButton = $("btn-google-switch");
const signOutButton = $("btn-google-signout");

// Une seule source de vérité : le même objet utilisateur alimente le badge,
// Mes projets et les opérations Firestore. Ne pas relire auth.currentUser
// dans les fonctions métier pendant que Firebase propage un changement d'état.

let currentUser = null;
let firstAuthState = true;
let resolveAuthReady;

const ready = new Promise((resolve) => {
  resolveAuthReady = resolve;
});

const projectListCache = new Map();

function setNotice(message) {
  const status = $("status");
  if (status) status.textContent = message;
}

function closeMenu() {
  if (menu) menu.hidden = true;
  if (button) button.setAttribute("aria-expanded", "false");
}

function describeError(error) {
  const code = error?.code || "";

  const messages = {
    "auth/unauthorized-domain":
      "Ce domaine n'est pas autorisé dans Firebase Authentication. Vérifie franck-hovet.github.io dans les domaines autorisés.",

    "auth/operation-not-allowed":
      "La connexion Google n'est pas activée dans Firebase Authentication.",

    "auth/popup-blocked":
      "Le navigateur a bloqué la fenêtre Google. Autorise les fenêtres pop-up pour franck-hovet.github.io, puis réessaie.",

    "auth/popup-closed-by-user":
      "La fenêtre Google a été fermée avant la fin de la connexion.",

    "auth/cancelled-popup-request":
      "Une autre fenêtre de connexion Google est déjà ouverte.",

    "auth/operation-not-supported-in-this-environment":
      "Ce navigateur ne permet pas cette fenêtre de connexion. Ouvre UNO Studio directement dans Safari ou Chrome, pas dans un navigateur intégré à une autre application.",

    "auth/network-request-failed":
      "Connexion Internet indisponible. Réessaie.",

    "auth/invalid-api-key":
      "La configuration Firebase (clé API) est invalide.",

    "auth/too-many-requests":
      "Trop de tentatives. Réessaie un peu plus tard.",

    "permission-denied":
      "Firestore refuse l'accès. Vérifie que les règles Firestore sont publiées.",

    "failed-precondition":
      "Cloud Firestore n'est pas initialisé ou sa configuration est incomplète.",

    "unavailable":
      "Le service Firebase est momentanément indisponible. Réessaie."
  };

  return messages[code] || error?.message ||
    "Une erreur Firebase inconnue s'est produite.";
}

function renderUser(user) {
  currentUser = user || null;

  if (!button || !menu) return;

  const connected = Boolean(currentUser);
  const photo = connected ? (currentUser.photoURL || "") : "";

  if (icon) icon.hidden = Boolean(photo);

  if (avatar) {
    avatar.hidden = !photo;

    if (photo) avatar.src = photo;
    else avatar.removeAttribute("src");
  }

  if (menuAvatar) {
    menuAvatar.hidden = !photo;

    if (photo) menuAvatar.src = photo;
    else menuAvatar.removeAttribute("src");
  }

  if (initial) {
    initial.hidden = !connected || Boolean(photo);

    initial.textContent = (
      currentUser?.displayName ||
      currentUser?.email ||
      "U"
    ).trim().charAt(0).toUpperCase();
  }

  if (connected) {
    const displayName =
      currentUser.displayName ||
      currentUser.email ||
      "Compte Google";

    if (name) name.textContent = displayName;
    if (email) email.textContent = currentUser.email || "";

    button.title =
      `${displayName}${currentUser.email ? " — " + currentUser.email : ""}`;

    button.setAttribute(
      "aria-label",
      `Compte Google : ${displayName}`
    );

  } else {
    if (name) name.textContent = "Aucun compte connecté";

    if (email) {
      email.textContent =
        "Connecte-toi pour sauvegarder tes projets dans le cloud.";
    }

    button.title = "Se connecter avec Google";

    button.setAttribute(
      "aria-label",
      "Se connecter avec Google"
    );

    closeMenu();
  }

  // Les composants UNO Studio sont prévenus immédiatement,
  // avec le même état de connexion.

  window.dispatchEvent(new CustomEvent("uno-auth-state-changed", {
    detail: {
      user: connected ? {
        uid: currentUser.uid,
        displayName: currentUser.displayName,
        email: currentUser.email,
        photoURL: currentUser.photoURL
      } : null
    }
  }));
}

// La persistance est configurée AVANT l'abonnement.
// ready attend le premier état authentifié/restauré communiqué par Firebase.

const persistenceReady = setPersistence(
  auth,
  browserLocalPersistence
).catch((error) => {
  console.warn(
    "UNO Studio : la persistance locale n'a pas pu être définie.",
    error
  );

  // Ne pas empêcher l'application de fonctionner si le navigateur
  // interdit cette persistance ; l'observateur Firebase reste la source de vérité.
});

if (button) button.disabled = true;

persistenceReady.then(() => {

  onAuthStateChanged(auth, (user) => {
    renderUser(user);

    if (firstAuthState) {
      firstAuthState = false;
      resolveAuthReady(currentUser);
    }

  }, (error) => {
    console.error(
      "UNO Studio — état d'authentification :",
      error
    );

    if (firstAuthState) {
      firstAuthState = false;
      resolveAuthReady(null);
    }

    setNotice(describeError(error));
  });

  getRedirectResult(auth).catch((error) => {
    console.error(
      "UNO Studio — retour de connexion Google :",
      error
    );

    setNotice(describeError(error));
  });
});

async function getReadyUser() {
  await ready;
  return currentUser;
}

function applySignedInUser(user) {
  // La résolution du popup peut précéder d'un court instant
  // le callback onAuthStateChanged.

  if (user && currentUser?.uid !== user.uid) {
    renderUser(user);
  }

  return currentUser || user || null;
}

function startGooglePopup(sourceButton = button) {
  if (!sourceButton) {
    return Promise.reject(
      new Error("Bouton de connexion introuvable.")
    );
  }

  sourceButton.disabled = true;
  setNotice("Ouverture de la connexion Google…");

  // Appel immédiat dans le clic/toucher utilisateur.
  let operation;

  try {
    operation = signInWithPopup(auth, provider);

  } catch (error) {
    sourceButton.disabled = false;
    setNotice(describeError(error));
    return Promise.reject(error);
  }

  return operation.then((result) => {
    const user = applySignedInUser(result.user);

    setNotice(
      `Connecté avec Google : ${
        user.email || user.displayName || "compte"
      }`
    );

    return user;

  }).catch((error) => {
    console.error(
      "UNO Studio — connexion Google :",
      error
    );

    setNotice(describeError(error));
    throw error;

  }).finally(() => {
    sourceButton.disabled = false;
  });
}

Promise.all([persistenceReady, ready]).finally(() => {
  if (button) button.disabled = false;
});

if (button) {
  button.addEventListener("click", () => {

    if (!currentUser) {
      startGooglePopup(button).catch(() => {});
      return;
    }

    const open = menu.hidden;

    menu.hidden = !open;

    button.setAttribute(
      "aria-expanded",
      String(open)
    );
  });
}

if (switchButton) {
  switchButton.addEventListener("click", () => {
    closeMenu();
    startGooglePopup(switchButton).catch(() => {});
  });
}

if (signOutButton) {
  signOutButton.addEventListener("click", async () => {
    signOutButton.disabled = true;

    try {
      await signOut(auth);

      renderUser(null);
      projectListCache.clear();
      closeMenu();

      setNotice("Déconnexion du compte Google effectuée.");

    } catch (error) {
      console.error(
        "UNO Studio — déconnexion :",
        error
      );

      setNotice(describeError(error));

    } finally {
      signOutButton.disabled = false;
    }
  });
}

document.addEventListener("pointerdown", (event) => {
  if (
    menu &&
    !menu.hidden &&
    !menu.contains(event.target) &&
    !button?.contains(event.target)
  ) {
    closeMenu();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeMenu();
});

// ================================================
// FIRESTORE — PROJETS PRIVÉS PAR COMPTE GOOGLE
// ================================================

function projectsCollection(uid) {
  return collection(db, "users", uid, "projects");
}

function projectIndexCollection(uid) {
  return collection(db, "users", uid, "projectIndex");
}

function stampToMillis(value) {
  return value?.toDate ? value.toDate().getTime() : 0;
}

function mapProjectSummary(item) {
  const value = item.data();
  const millis = stampToMillis(value.updatedAt);

  return {
    id: item.id,
    name: value.name || "Projet sans nom",
    nodes: Number(value.nodes) || 0,
    updatedMillis: millis,

    date: millis
      ? new Date(millis).toLocaleString("fr-FR")
      : "Enregistrement récent"
  };
}

// ENREGISTRER UN PROJET

async function saveProject(projectId, projectName, data) {
  const user = await getReadyUser();

  if (!user) {
    throw new Error(
      "Connecte-toi avec Google avant d'enregistrer dans le cloud."
    );
  }

  const serialized = JSON.stringify(data);
  const bytes = new TextEncoder().encode(serialized).length;

  if (bytes > 850000) {
    throw new Error(
      "Ce projet est trop volumineux pour un seul document cloud (limite de sécurité : 850 Ko). Télécharge une copie .unostudio."
    );
  }

  const projectRef = projectId
    ? doc(db, "users", user.uid, "projects", projectId)
    : doc(projectsCollection(user.uid));

  const indexRef = doc(
    projectIndexCollection(user.uid),
    projectRef.id
  );

  const now = serverTimestamp();

  const nameValue = String(
    projectName || "Mon projet"
  ).slice(0, 120);

  const nodeCount = Array.isArray(data.nodes)
    ? data.nodes.length
    : 0;

  const projectPayload = {
    name: nameValue,
    data,
    nodes: nodeCount,
    updatedAt: now
  };

  const indexPayload = {
    name: nameValue,
    nodes: nodeCount,
    updatedAt: now
  };

  if (!projectId) {
    projectPayload.createdAt = now;
    indexPayload.createdAt = now;
  }

  const batch = writeBatch(db);

  batch.set(projectRef, projectPayload, { merge: true });
  batch.set(indexRef, indexPayload, { merge: true });

  await batch.commit();

  projectListCache.delete(user.uid);

  return {
    id: projectRef.id
  };
}

// AFFICHER LES PROJETS

async function listProjects() {
  const user = await getReadyUser();

  if (!user) {
    throw new Error(
      "Aucun compte Google actif. Vérifie la connexion au compte."
    );
  }

  const cached = projectListCache.get(user.uid);

  if (cached && Date.now() - cached.at < 12000) {
    return cached.items;
  }

  const indexRef = projectIndexCollection(user.uid);

  let snapshot = await getDocs(
    query(
      indexRef,
      orderBy("updatedAt", "desc"),
      limit(100)
    )
  );

  // Migration des anciens projets qui précèdent l'index rapide.
  if (snapshot.empty) {
    const legacy = await getDocs(
      query(
        projectsCollection(user.uid),
        limit(100)
      )
    );

    if (!legacy.empty) {
      const batch = writeBatch(db);

      legacy.docs.forEach((item) => {
        const value = item.data();

        batch.set(doc(indexRef, item.id), {
          name: String(
            value.name || "Projet sans nom"
          ).slice(0, 120),

          nodes:
            Number(value.nodes) ||
            (
              Array.isArray(value.data?.nodes)
                ? value.data.nodes.length
                : 0
            ),

          updatedAt: value.updatedAt || serverTimestamp(),

          ...(value.createdAt
            ? { createdAt: value.createdAt }
            : {})
        }, { merge: true });
      });

      await batch.commit();

      snapshot = await getDocs(
        query(
          indexRef,
          orderBy("updatedAt", "desc"),
          limit(100)
        )
      );
    }
  }

  const items = snapshot.docs
    .map(mapProjectSummary)
    .sort(
      (a, b) => b.updatedMillis - a.updatedMillis
    );

  projectListCache.set(user.uid, {
    at: Date.now(),
    items
  });

  return items;
}

// OUVRIR UN PROJET

async function loadProject(projectId) {
  const user = await getReadyUser();

  if (!user) {
    throw new Error(
      "Connecte-toi avec Google pour ouvrir tes projets cloud."
    );
  }

  const snapshot = await getDoc(
    doc(db, "users", user.uid, "projects", projectId)
  );

  return snapshot.exists()
    ? {
        id: snapshot.id,
        ...snapshot.data()
      }
    : null;
}

// SUPPRIMER UN PROJET

async function deleteProject(projectId) {
  const user = await getReadyUser();

  if (!user) {
    throw new Error(
      "Connecte-toi avec Google pour supprimer tes projets cloud."
    );
  }

  const batch = writeBatch(db);

  batch.delete(
    doc(db, "users", user.uid, "projects", projectId)
  );

  batch.delete(
    doc(db, "users", user.uid, "projectIndex", projectId)
  );

  await batch.commit();

  projectListCache.delete(user.uid);
}

// ================================================
// API UTILISÉE PAR UNO STUDIO
// ================================================

window.UnoCloud = {
  ready,

  getCurrentUser: () => currentUser,

  getCurrentUserAsync: getReadyUser,

  signIn: () => startGooglePopup(button),

  signOut: async () => {
    await signOut(auth);
    renderUser(null);
    projectListCache.clear();
  },

  saveProject,
  listProjects,
  loadProject,
  deleteProject,
  describeError
};
