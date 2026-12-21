// UNO Studio V34 — authentification Google et projets Cloud Firestore.
// Une seule instance Firebase/Auth est partagée par l'avatar, Mes projets et Enregistrer.
// Les sessions sont conservées sur cet appareil avec browserLocalPersistence.

import { getApps, initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import {
  getAuth,
  GoogleAuthProvider,
  onAuthStateChanged,
  setPersistence,
  browserLocalPersistence,
  signInWithPopup,
  signInWithRedirect,
  getRedirectResult,
  signOut
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";
import {
  getFirestore,
  collection,
  doc,
  getDoc,
  getDocs,
  query,
  limit,
  serverTimestamp,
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

const APP_NAME = "uno-studio-web-auth";
const existingApp = getApps().find((item) => item.name === APP_NAME);
const firebaseApp = existingApp || initializeApp(firebaseConfig, APP_NAME);
const auth = getAuth(firebaseApp);
const db = getFirestore(firebaseApp);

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

let currentUser = null;
let authInitialized = false;
let resolveFirstAuthState;

const firstAuthState = new Promise((resolve) => {
  resolveFirstAuthState = resolve;
});

const projectListCache = new Map();
const migratedUsers = new Set();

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
      "Ce domaine n'est pas autorisé dans Firebase Authentication. Vérifie franck-hovet.github.io.",

    "auth/operation-not-allowed":
      "La connexion Google n'est pas activée dans Firebase Authentication.",

    "auth/popup-blocked":
      "Le navigateur a bloqué la fenêtre Google. Autorise les fenêtres pop-up ou réessaie.",

    "auth/popup-closed-by-user":
      "La fenêtre Google a été fermée avant la fin de la connexion.",

    "auth/cancelled-popup-request":
      "Une autre fenêtre de connexion Google est déjà ouverte.",

    "auth/operation-not-supported-in-this-environment":
      "Ce navigateur ne permet pas cette fenêtre de connexion. Ouvre UNO Studio directement dans Safari ou Chrome.",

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

  return messages[code] ||
    error?.message ||
    "Une erreur Firebase inconnue s'est produite.";
}

function dispatchAuthState(user) {
  window.dispatchEvent(new CustomEvent("uno-auth-state-changed", {
    detail: {
      ready: authInitialized,
      user: user ? {
        uid: user.uid,
        displayName: user.displayName || "",
        email: user.email || "",
        photoURL: user.photoURL || ""
      } : null
    }
  }));
}

function renderUser(user) {
  currentUser = user || null;

  const connected = Boolean(currentUser);
  const photo = connected ? (currentUser.photoURL || "") : "";

  // L'interface du compte est mise à jour si les éléments sont présents.
  if (button && menu) {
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
        currentUser?.displayName || currentUser?.email || "U"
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
  }

  dispatchAuthState(currentUser);
}

// 1) La persistance locale est établie avant d'autoriser les opérations cloud.
// 2) authStateReady() attend la restauration du compte stocké par Firebase.

const persistenceReady = setPersistence(
  auth,
  browserLocalPersistence
).catch((error) => {
  console.warn(
    "UNO Studio : persistance locale non disponible, vérification de la session Firebase.",
    error
  );
});

if (button) button.disabled = true;

onAuthStateChanged(auth, (user) => {
  currentUser = user || null;
  resolveFirstAuthState(currentUser);

  if (authInitialized) {
    projectListCache.clear();
    renderUser(currentUser);
  }

});

const ready = (async () => {
  await persistenceReady;

  if (typeof auth.authStateReady === "function") {
    await auth.authStateReady();
  } else {
    await firstAuthState;
  }

  currentUser = auth.currentUser || null;
  authInitialized = true;

  renderUser(currentUser);

  return currentUser;
})();

ready.then(() => {
  getRedirectResult(auth).catch((error) => {
    console.error(
      "UNO Studio — retour de connexion Google :",
      error
    );

    setNotice(describeError(error));
  });

}).catch((error) => {
  console.error(
    "UNO Studio — initialisation Firebase Auth :",
    error
  );

  setNotice(describeError(error));
});

async function getCurrentUserAsync() {
  await ready;

  const latest = auth.currentUser || null;

  if ((currentUser?.uid || null) !== (latest?.uid || null)) {
    currentUser = latest;
    projectListCache.clear();
    renderUser(latest);
  }

  return latest;
}

function startGooglePopup(sourceButton = button) {
  if (!sourceButton) {
    return Promise.reject(
      new Error("Bouton de connexion introuvable.")
    );
  }

  sourceButton.disabled = true;
  setNotice("Ouverture de la connexion Google…");

  // L'appel popup est lancé directement dans le clic/toucher utilisateur.
  let popupOperation;

  try {
    popupOperation = signInWithPopup(auth, provider);

  } catch (error) {
    sourceButton.disabled = false;
    setNotice(describeError(error));
    return Promise.reject(error);
  }

  return popupOperation.then(async (result) => {
    currentUser = result.user;
    renderUser(currentUser);

    setNotice(
      `Connecté avec Google : ${
        result.user.email ||
        result.user.displayName ||
        "compte"
      }`
    );

    return result.user;

  }).catch(async (error) => {

    // Sur certains navigateurs mobiles, le popup est interdit : redirection de secours.
    if (
      error?.code === "auth/popup-blocked" ||
      error?.code === "auth/operation-not-supported-in-this-environment"
    ) {
      try {
        await signInWithRedirect(auth, provider);
        return null;

      } catch (redirectError) {
        setNotice(describeError(redirectError));
        throw redirectError;
      }
    }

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

if (button) {
  ready.then(
    () => {
      button.disabled = false;
    },
    (error) => {
      button.disabled = false;
      setNotice(describeError(error));
    }
  );

  button.addEventListener("click", () => {
    if (!authInitialized || !currentUser) {
      startGooglePopup(button).catch(() => {});
      return;
    }

    const open = menu ? menu.hidden : false;

    if (menu) menu.hidden = !open;

    button.setAttribute("aria-expanded", String(open));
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

      currentUser = null;
      projectListCache.clear();
      renderUser(null);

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
  return collection(
    db,
    "users",
    uid,
    "projects"
  );
}

function projectIndexCollection(uid) {
  return collection(
    db,
    "users",
    uid,
    "projectIndex"
  );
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

function migrationWasDone(uid) {
  if (migratedUsers.has(uid)) return true;

  try {
    return localStorage.getItem(
      `uno.cloudIndexMigrated.${uid}`
    ) === "1";

  } catch (_) {
    return false;
  }
}

function markMigrationDone(uid) {
  migratedUsers.add(uid);

  try {
    localStorage.setItem(
      `uno.cloudIndexMigrated.${uid}`,
      "1"
    );

  } catch (_) {
    // Le cache mémoire évite de relancer la migration dans cette session.
  }
}

// Les anciennes versions ne créaient pas projectIndex.
// On migre une seule fois les résumés des projets existants.

async function migrateLegacyProjectIndex(uid) {
  if (migrationWasDone(uid)) return;

  const [legacySnapshot, indexSnapshot] = await Promise.all([
    getDocs(query(projectsCollection(uid), limit(200))),
    getDocs(query(projectIndexCollection(uid), limit(200)))
  ]);

  const indexedIds = new Set(
    indexSnapshot.docs.map((item) => item.id)
  );

  const missing = legacySnapshot.docs.filter(
    (item) => !indexedIds.has(item.id)
  );

  for (
    let offset = 0;
    offset < missing.length;
    offset += 400
  ) {
    const batch = writeBatch(db);

    for (const item of missing.slice(offset, offset + 400)) {
      const value = item.data();

      batch.set(
        doc(projectIndexCollection(uid), item.id),
        {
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

          updatedAt:
            value.updatedAt ||
            value.createdAt ||
            serverTimestamp(),

          ...(value.createdAt
            ? { createdAt: value.createdAt }
            : {})

        },
        { merge: true }
      );
    }

    await batch.commit();
  }

  markMigrationDone(uid);
}


// ENREGISTRER UN PROJET

async function saveProject(projectId, projectName, data) {
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error(
      "Aucun compte Google actif. Connecte-toi avant d'enregistrer dans le cloud."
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
    ? doc(
        db,
        "users",
        user.uid,
        "projects",
        projectId
      )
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

  const batch = writeBatch(db);

  batch.set(
    projectRef,
    {
      name: nameValue,
      data,
      nodes: nodeCount,
      updatedAt: now,
      ...(projectId ? {} : { createdAt: now })
    },
    { merge: true }
  );

  batch.set(
    indexRef,
    {
      name: nameValue,
      nodes: nodeCount,
      updatedAt: now,
      ...(projectId ? {} : { createdAt: now })
    },
    { merge: true }
  );

  await batch.commit();

  projectListCache.delete(user.uid);

  return {
    id: projectRef.id,
    uid: user.uid
  };
}


// AFFICHER LES PROJETS

async function listProjects() {
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error(
      "Aucun compte Google connecté. La session n'est pas restaurée."
    );
  }

  const cached = projectListCache.get(user.uid);

  if (cached && Date.now() - cached.at < 8000) {
    return cached.items;
  }

  // Migration éventuelle des anciens projets uniquement lors de la première visite.
  await migrateLegacyProjectIndex(user.uid);

  // L'index contient uniquement le nom, le nombre de blocs et la date.
  const snapshot = await getDocs(
    query(
      projectIndexCollection(user.uid),
      limit(200)
    )
  );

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
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error(
      "Aucun compte Google connecté. Connecte-toi pour ouvrir tes projets cloud."
    );
  }

  const snapshot = await getDoc(
    doc(
      db,
      "users",
      user.uid,
      "projects",
      projectId
    )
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
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error(
      "Aucun compte Google connecté. Connecte-toi pour supprimer tes projets cloud."
    );
  }

  const batch = writeBatch(db);

  batch.delete(
    doc(
      db,
      "users",
      user.uid,
      "projects",
      projectId
    )
  );

  batch.delete(
    doc(
      db,
      "users",
      user.uid,
      "projectIndex",
      projectId
    )
  );

  await batch.commit();

  projectListCache.delete(user.uid);
}


// ================================================
// API UTILISÉE PAR UNO STUDIO
// ================================================

window.UnoCloud = {
  ready,

  getCurrentUser: () => (
    authInitialized ? auth.currentUser : currentUser
  ),

  getCurrentUserAsync,

  signIn: () => startGooglePopup(button),

  signOut: async () => {
    await signOut(auth);

    currentUser = null;
    projectListCache.clear();
    renderUser(null);
  },

  saveProject,
  listProjects,
  loadProject,
  deleteProject,

  describeError,

  invalidateProjects: (uid) => {
    if (uid) {
      projectListCache.delete(uid);
    } else {
      projectListCache.clear();
    }
  }
};
