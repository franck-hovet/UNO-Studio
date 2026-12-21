
// UNO Studio V34 — connexion Google et sauvegarde Firestore fiable.
// Une sauvegarde n'est confirmée qu'après la réponse du serveur.

import { getApps, initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";

import {
  getAuth, GoogleAuthProvider, onAuthStateChanged, setPersistence,
  browserLocalPersistence, signInWithPopup, signInWithRedirect,
  getRedirectResult, signOut
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

import {
  getFirestore, collection, doc, getDoc, getDocs, getDocsFromServer,
  query, limit, serverTimestamp, writeBatch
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
const firebaseApp = getApps().find((item) => item.name === APP_NAME)
  || initializeApp(firebaseConfig, APP_NAME);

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
let resolveAuthReady;

const authReady = new Promise((resolve) => {
  resolveAuthReady = resolve;
});

const projectListCache = new Map();

let activityNode = null;
let activityTimer = null;


// ================================================
// ERREURS
// ================================================

function setNotice(message) {
  const node = $("status");
  if (node) node.textContent = message;
}

function describeError(error) {
  const code = error?.code || "";

  const messages = {
    "auth/unauthorized-domain":
      "Domaine non autorisé dans Firebase Authentication : vérifie franck-hovet.github.io.",

    "auth/operation-not-allowed":
      "La connexion Google n'est pas activée dans Firebase Authentication.",

    "auth/popup-blocked":
      "La fenêtre Google a été bloquée. Autorise les fenêtres pop-up ou réessaie.",

    "auth/popup-closed-by-user":
      "La fenêtre Google a été fermée avant la fin de la connexion.",

    "auth/network-request-failed":
      "Connexion Internet indisponible.",

    "auth/invalid-api-key":
      "La clé API Firebase est invalide.",

    "auth/too-many-requests":
      "Trop de tentatives. Réessaie plus tard.",

    "permission-denied":
      "Firestore refuse l'écriture. Vérifie les règles Firestore pour users/{uid}/projects et users/{uid}/projectIndex.",

    "unavailable":
      "Firebase est injoignable. Vérifie la connexion Internet.",

    "deadline-exceeded":
      "Firebase n'a pas répondu à temps.",

    "resource-exhausted":
      "Limite de taille ou de quota Firebase atteinte.",

    "invalid-argument":
      "Les données du projet contiennent une valeur non acceptée par Firestore."
  };

  return messages[code] || error?.message || "Erreur Firebase inconnue.";
}


// ================================================
// BARRE DE PROGRESSION
// ================================================

function ensureActivity() {
  if (activityNode?.isConnected) return activityNode;

  const footer = $("statusbar");
  if (!footer) return null;

  if (!$("uno-cloud-activity-style")) {
    const style = document.createElement("style");
    style.id = "uno-cloud-activity-style";

    style.textContent = `
      #statusbar .uno-cloud-activity {
        display:inline-flex;
        align-items:center;
        gap:6px;
        flex:0 1 auto;
        min-width:0;
        max-width:170px;
        margin:0 7px;
        white-space:nowrap;
        font-size:11px;
        line-height:1;
        color:var(--status-fg);
      }

      #statusbar .uno-cloud-activity[hidden],
      #statusbar .uno-cloud-track[hidden] {
        display:none !important;
      }

      #statusbar .uno-cloud-label {
        overflow:hidden;
        text-overflow:ellipsis;
        max-width:95px;
      }

      #statusbar .uno-cloud-track {
        position:relative;
        display:block;
        width:58px;
        height:4px;
        flex:0 0 58px;
        border-radius:4px;
        overflow:hidden;
        background:color-mix(in srgb,var(--status-fg) 22%,transparent);
      }

      #statusbar .uno-cloud-fill {
        position:absolute;
        inset:0 auto 0 0;
        width:2%;
        border-radius:4px;
        background:var(--accent,#3b82f6);
        transition:width 27s linear;
      }

      #statusbar .uno-cloud-activity[data-state=done] {
        color:#22c55e;
      }

      #statusbar .uno-cloud-activity[data-state=error] {
        color:#f87171;
      }

      #statusbar .uno-cloud-activity[data-state=done] .uno-cloud-fill {
        width:100% !important;
        background:#22c55e;
        transition:width .2s ease;
      }

      #statusbar .uno-cloud-activity[data-state=error] .uno-cloud-fill {
        width:100% !important;
        background:#f87171;
        transition:width .2s ease;
      }

      @media(max-width:900px) {
        #statusbar .uno-cloud-activity {
          gap:4px;
          max-width:115px;
          margin:0 3px;
        }

        #statusbar .uno-cloud-label {
          max-width:68px;
        }

        #statusbar .uno-cloud-track {
          width:38px;
          flex-basis:38px;
        }
      }

      @media(prefers-reduced-motion:reduce) {
        #statusbar .uno-cloud-fill {
          transition:none !important;
        }
      }
    `;

    document.head.appendChild(style);
  }

  const el = document.createElement("span");
  el.id = "uno-cloud-activity";
  el.className = "uno-cloud-activity";
  el.hidden = true;

  el.setAttribute("role", "status");
  el.setAttribute("aria-live", "polite");

  el.innerHTML = `
    <span class="uno-cloud-label"></span>
    <span class="uno-cloud-track">
      <i class="uno-cloud-fill"></i>
    </span>
  `;

  const spacer = footer.querySelector(".spacer");
  footer.insertBefore(el, spacer || null);

  activityNode = el;
  return el;
}

function showActivity(label, state = "busy") {
  clearTimeout(activityTimer);

  const el = ensureActivity();
  if (!el) return;

  el.querySelector(".uno-cloud-label").textContent = label;

  const track = el.querySelector(".uno-cloud-track");
  const fill = el.querySelector(".uno-cloud-fill");

  track.hidden = state === "error";
  el.dataset.state = state;
  el.hidden = false;

  if (state === "busy") {
    fill.style.transition = "none";
    fill.style.width = "2%";

    void fill.offsetWidth;

    fill.style.transition = "width 27s linear";
    fill.style.width = "90%";

  } else {
    fill.style.transition = "width .2s ease";
    fill.style.width = "100%";
  }
}

function finishActivity(label, state = "done", delay = 3000) {
  showActivity(label, state);

  const el = activityNode;
  if (!el) return;

  activityTimer = setTimeout(() => {
    if (activityNode === el) el.hidden = true;
  }, delay);
}


// ================================================
// COMPTE GOOGLE
// ================================================

function closeMenu() {
  if (menu) menu.hidden = true;
  if (button) button.setAttribute("aria-expanded", "false");
}

function dispatchAuth(user) {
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
  const photo = connected ? currentUser.photoURL || "" : "";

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

    if (button) {
      button.title = `${displayName}${currentUser.email ? " — " + currentUser.email : ""}`;
      button.setAttribute("aria-label", `Compte Google : ${displayName}`);
    }

  } else {
    if (name) name.textContent = "Aucun compte connecté";

    if (email) {
      email.textContent =
        "Connecte-toi pour sauvegarder tes projets dans le cloud.";
    }

    if (button) {
      button.title = "Se connecter avec Google";
      button.setAttribute("aria-label", "Se connecter avec Google");
    }

    closeMenu();
  }

  dispatchAuth(currentUser);
}


// ================================================
// RESTAURATION DE SESSION
// ================================================

const persistenceReady = setPersistence(
  auth,
  browserLocalPersistence
).catch((error) => {
  console.warn("UNO Studio : persistance navigateur indisponible.", error);
});

if (button) button.disabled = true;

persistenceReady.then(() => {
  let first = true;

  onAuthStateChanged(auth, (user) => {
    currentUser = user || null;
    renderUser(currentUser);

    if (first) {
      first = false;
      authInitialized = true;
      resolveAuthReady(currentUser);

      if (button) button.disabled = false;
    }

  }, (error) => {
    console.error("Firebase Auth :", error);

    if (first) {
      first = false;
      authInitialized = true;
      resolveAuthReady(null);

      if (button) button.disabled = false;
    }

    setNotice(describeError(error));
  });

  getRedirectResult(auth).catch((error) => {
    console.error("Retour Google :", error);
    setNotice(describeError(error));
  });

}).catch((error) => {
  console.error("Initialisation Firebase Auth :", error);

  authInitialized = true;
  resolveAuthReady(null);

  if (button) button.disabled = false;
});

async function getCurrentUserAsync() {
  await authReady;
  currentUser = auth.currentUser || currentUser || null;
  return currentUser;
}


// ================================================
// CONNEXION
// ================================================

function startGooglePopup(sourceButton = button) {
  if (!sourceButton) {
    return Promise.reject(new Error("Bouton de connexion introuvable."));
  }

  sourceButton.disabled = true;

  let operation;

  try {
    operation = signInWithPopup(auth, provider);

  } catch (error) {
    sourceButton.disabled = false;
    setNotice(describeError(error));
    return Promise.reject(error);
  }

  return operation.then((result) => {
    renderUser(result.user);
    return result.user;

  }).catch(async (error) => {

    if (
      error?.code === "auth/popup-blocked" ||
      error?.code === "auth/operation-not-supported-in-this-environment"
    ) {
      await signInWithRedirect(auth, provider);
      return null;
    }

    setNotice(describeError(error));
    throw error;

  }).finally(() => {
    sourceButton.disabled = false;
  });
}

if (button) {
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
      projectListCache.clear();
      renderUser(null);

    } catch (error) {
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
// FIRESTORE
// ================================================

function projectsCollection(uid) {
  return collection(db, "users", uid, "projects");
}

function projectIndexCollection(uid) {
  return collection(db, "users", uid, "projectIndex");
}

// Protection contre les attentes infinies.
// Le délai ne prétend pas mesurer la progression réelle du réseau.

function timeout(promise, milliseconds, message) {
  let timer;

  const guard = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(message)), milliseconds);
  });

  return Promise.race([promise, guard]).finally(() => clearTimeout(timer));
}

// Identifiant conservé pour qu'une nouvelle tentative d'enregistrement
// utilise le même document au lieu de créer des doublons.

function pendingKey(uid, localId) {
  return `uno.cloud.pending.${uid}.${String(localId).replace(/[^a-zA-Z0-9_-]/g, "_")}`;
}

function getOrCreateProjectRef(uid, projectId, localId) {
  if (projectId) {
    return doc(db, "users", uid, "projects", projectId);
  }

  if (localId) {
    const key = pendingKey(uid, localId);

    try {
      const existing = localStorage.getItem(key);

      if (existing) {
        return doc(db, "users", uid, "projects", existing);
      }
    } catch (_) {}

    const ref = doc(projectsCollection(uid));

    try {
      localStorage.setItem(key, ref.id);
    } catch (_) {}

    return ref;
  }

  return doc(projectsCollection(uid));
}


// ================================================
// ENREGISTREMENT CLOUD
// ================================================

async function saveProject(projectId, projectName, data, localId = null) {
  showActivity("Enregistrement…", "busy");

  try {
    const user = await timeout(
      getCurrentUserAsync(),
      12000,
      "Firebase n'a pas terminé de restaurer le compte. Recharge la page et réessaie."
    );

    if (!user) {
      throw new Error(
        "Aucun compte Google actif. Connecte-toi avant d'enregistrer dans le cloud."
      );
    }

    // Nettoyage JSON : élimine notamment les valeurs undefined
    // que Firestore ne sait pas enregistrer.

    let cleanData;
    let serialized;

    try {
      serialized = JSON.stringify(data);

      if (typeof serialized !== "string") {
        throw new Error("Le projet ne peut pas être converti en JSON.");
      }

      cleanData = JSON.parse(serialized);

    } catch (error) {
      throw new Error(
        `Impossible de préparer les données du projet : ${error.message}`
      );
    }

    const bytes = new TextEncoder().encode(serialized).length;

    if (bytes > 850000) {
      throw new Error(
        `Projet trop volumineux (${Math.round(bytes / 1024)} Ko). La limite conseillée est de 850 Ko ; télécharge une copie .unostudio.`
      );
    }

    const projectRef = getOrCreateProjectRef(
      user.uid,
      projectId,
      localId
    );

    const indexRef = doc(
      projectIndexCollection(user.uid),
      projectRef.id
    );

    const now = serverTimestamp();

    const nameValue = String(
      projectName || cleanData.project || "Mon projet"
    ).slice(0, 120);

    const nodeCount = Array.isArray(cleanData.nodes)
      ? cleanData.nodes.length
      : 0;

    // Enregistrement atomique des deux documents.

    const batch = writeBatch(db);

    batch.set(projectRef, {
      name: nameValue,
      data: cleanData,
      nodes: nodeCount,
      updatedAt: now,
      ...(projectId ? {} : { createdAt: now })
    }, { merge: true });

    batch.set(indexRef, {
      name: nameValue,
      nodes: nodeCount,
      updatedAt: now,
      ...(projectId ? {} : { createdAt: now })
    }, { merge: true });

    // Maximum 30 secondes pour obtenir la confirmation du serveur.
    // Si le réseau est indisponible, on ne prétend pas que le cloud a enregistré.

    await timeout(
      batch.commit(),
      30000,
      "Aucune confirmation du serveur Firebase après 30 secondes. La copie locale est conservée. Vérifie Internet et les règles Firestore, puis réessaie."
    );

    // Nettoyer l'identifiant temporaire seulement après confirmation.
    if (!projectId && localId) {
      try {
        localStorage.removeItem(pendingKey(user.uid, localId));
      } catch (_) {}
    }

    projectListCache.delete(user.uid);

    finishActivity("Enregistré", "done", 3000);

    return {
      id: projectRef.id,
      uid: user.uid
    };

  } catch (error) {
    console.error(
      "UNO Studio — sauvegarde cloud :",
      error,
      error?.code || ""
    );

    finishActivity(
      "Échec de l'enregistrement",
      "error",
      5000
    );

    if (error?.code) {
      error.message = `${describeError(error)} (code : ${error.code})`;
    }

    throw error;
  }
}


// ================================================
// LISTE DES PROJETS
// ================================================

function mapProjectSummary(item) {
  const value = item.data();

  const millis = value.updatedAt?.toDate
    ? value.updatedAt.toDate().getTime()
    : 0;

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

async function listProjects(options = {}) {
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error("Aucun compte Google connecté.");
  }

  const cached = projectListCache.get(user.uid);

  if (
    !options.force &&
    cached &&
    Date.now() - cached.at < 1500
  ) {
    return cached.items;
  }

  showActivity("Chargement des projets…", "busy");

  try {
    const indexQuery = query(
      projectIndexCollection(user.uid),
      limit(200)
    );

    let snapshot;

    try {
      snapshot = await timeout(
        getDocsFromServer(indexQuery),
        25000,
        "Le serveur Firebase ne répond pas pour la liste des projets après 25 secondes."
      );

    } catch (error) {
      if (error.message?.includes("après 25 secondes")) throw error;

      if (
        !["unavailable", "deadline-exceeded", "network-request-failed"].includes(error?.code)
      ) {
        throw error;
      }

      snapshot = await getDocs(indexQuery);
    }

    let items = snapshot.docs
      .map(mapProjectSummary)
      .sort((a, b) => b.updatedMillis - a.updatedMillis);

    // Récupération des anciens projets s'ils n'ont pas encore d'index.

    if (!items.length) {
      let legacy;

      try {
        legacy = await timeout(
          getDocsFromServer(
            query(projectsCollection(user.uid), limit(200))
          ),
          25000,
          "Le serveur Firebase ne répond pas pour les anciens projets."
        );

      } catch (error) {
        if (error.message?.includes("après 25 secondes")) throw error;

        if (
          !["unavailable", "deadline-exceeded", "network-request-failed"].includes(error?.code)
        ) {
          throw error;
        }

        legacy = await getDocs(
          query(projectsCollection(user.uid), limit(200))
        );
      }

      items = legacy.docs
        .map(mapProjectSummary)
        .sort((a, b) => b.updatedMillis - a.updatedMillis);

      // Réparation des index sans retarder l'affichage.

      if (legacy.docs.length) {
        void (async () => {
          try {
            for (
              let offset = 0;
              offset < legacy.docs.length;
              offset += 400
            ) {
              const batch = writeBatch(db);

              for (const item of legacy.docs.slice(offset, offset + 400)) {
                const value = item.data();

                batch.set(
                  doc(projectIndexCollection(user.uid), item.id),
                  {
                    name: String(
                      value.name || value.project || "Projet sans nom"
                    ).slice(0, 120),

                    nodes:
                      Number(value.nodes) ||
                      (Array.isArray(value.data?.nodes)
                        ? value.data.nodes.length
                        : 0),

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

          } catch (error) {
            console.warn(
              "UNO Studio : index des anciens projets non réparé.",
              error
            );
          }
        })();
      }
    }

    projectListCache.set(user.uid, {
      at: Date.now(),
      items
    });

    finishActivity("Projets chargés", "done", 1800);

    return items;

  } catch (error) {
    finishActivity("Chargement impossible", "error", 4500);
    throw error;
  }
}


// ================================================
// OUVRIR UN PROJET
// ================================================

async function loadProject(projectId) {
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error("Aucun compte Google connecté.");
  }

  showActivity("Ouverture du projet…", "busy");

  try {
    const snapshot = await timeout(
      getDoc(doc(db, "users", user.uid, "projects", projectId)),
      25000,
      "Le serveur Firebase ne répond pas pour l'ouverture du projet après 25 secondes."
    );

    if (!snapshot.exists()) {
      finishActivity("Projet introuvable", "error", 3500);
      return null;
    }

    finishActivity("Projet ouvert", "done", 1500);

    return {
      id: snapshot.id,
      ...snapshot.data()
    };

  } catch (error) {
    finishActivity("Ouverture impossible", "error", 4500);
    throw error;
  }
}


// ================================================
// SUPPRIMER UN PROJET
// ================================================

async function deleteProject(projectId) {
  const user = await getCurrentUserAsync();

  if (!user) {
    throw new Error("Aucun compte Google connecté.");
  }

  const batch = writeBatch(db);

  batch.delete(
    doc(db, "users", user.uid, "projects", projectId)
  );

  batch.delete(
    doc(db, "users", user.uid, "projectIndex", projectId)
  );

  await timeout(
    batch.commit(),
    25000,
    "Le serveur Firebase ne répond pas pour la suppression."
  );

  projectListCache.delete(user.uid);

  finishActivity("Projet supprimé", "done", 1800);
}


// ================================================
// API UNO STUDIO
// ================================================

window.UnoCloud = {
  ready: authReady,

  getCurrentUser: () => (
    authInitialized ? auth.currentUser : currentUser
  ),

  getCurrentUserAsync,

  signIn: () => startGooglePopup(button),

  signOut: async () => {
    await signOut(auth);
    projectListCache.clear();
    renderUser(null);
  },

  saveProject,
  listProjects,
  loadProject,
  deleteProject,
  describeError,

  showActivity: (label) => {
    showActivity(label || "Synchronisation…", "busy");
  },

  finishActivity: (label) => {
    finishActivity(label || "Terminé", "done");
  },

  invalidateProjects: (uid) => {
    if (uid) projectListCache.delete(uid);
    else projectListCache.clear();
  }
};
