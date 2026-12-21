
// UNO Studio V34 — Firebase Authentication + Cloud Firestore
// Version optimisée : chargement rapide, sauvegarde cloud et barre de progression.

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
  getDocsFromServer,
  query,
  limit,
  serverTimestamp,
  writeBatch
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-firestore.js";


// ================================================
// CONFIGURATION FIREBASE
// ================================================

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

const existingApp = getApps().find(
  (item) => item.name === APP_NAME
);

const firebaseApp = existingApp ||
  initializeApp(firebaseConfig, APP_NAME);

const auth = getAuth(firebaseApp);
const db = getFirestore(firebaseApp);

const provider = new GoogleAuthProvider();

provider.setCustomParameters({
  prompt: "select_account"
});


// ================================================
// ÉLÉMENTS DE L'INTERFACE
// ================================================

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

const ready = (async () => {
  return null;
})();

const projectListCache = new Map();

let cloudActivityElement = null;
let cloudActivityHideTimer = null;


// ================================================
// BARRE DE PROGRESSION DANS LA BARRE INFÉRIEURE
// ================================================

function ensureCloudActivityElement() {

  if (cloudActivityElement?.isConnected) {
    return cloudActivityElement;
  }

  const footer = $("statusbar");

  if (!footer) return null;

  let style = $("uno-cloud-activity-style");

  if (!style) {

    style = document.createElement("style");
    style.id = "uno-cloud-activity-style";

    style.textContent = `

      #statusbar .uno-cloud-activity {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        flex: 0 1 auto;
        min-width: 0;
        max-width: 170px;
        margin: 0 8px;
        white-space: nowrap;
        color: var(--status-fg);
        font-size: 11px;
        line-height: 1;
      }

      #statusbar .uno-cloud-activity[hidden] {
        display: none !important;
      }

      #statusbar .uno-cloud-activity-label {
        display: block;
        min-width: 0;
        max-width: 105px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      #statusbar .uno-cloud-activity-track {
        display: block;
        position: relative;
        flex: 0 0 54px;
        width: 54px;
        height: 3px;
        overflow: hidden;
        border-radius: 4px;
        background: color-mix(
          in srgb,
          var(--status-fg) 22%,
          transparent
        );
      }

      #statusbar .uno-cloud-activity-track[hidden] {
        display: none !important;
      }

      #statusbar .uno-cloud-activity-track i {
        display: block;
        position: absolute;
        inset: 0 auto 0 0;
        width: 36%;
        border-radius: 4px;
        background: var(--accent, #3b82f6);
        animation: uno-cloud-indeterminate 1.05s ease-in-out infinite;
      }

      #statusbar .uno-cloud-activity[data-state="done"] {
        color: #22c55e;
      }

      #statusbar .uno-cloud-activity[data-state="error"] {
        color: #f87171;
      }

      @keyframes uno-cloud-indeterminate {
        0% {
          transform: translateX(-115%);
        }
        100% {
          transform: translateX(300%);
        }
      }

      @media (max-width: 900px) {

        #statusbar .uno-cloud-activity {
          gap: 5px;
          max-width: 118px;
          margin: 0 4px;
        }

        #statusbar .uno-cloud-activity-label {
          max-width: 72px;
        }

        #statusbar .uno-cloud-activity-track {
          flex-basis: 38px;
          width: 38px;
        }

      }

      @media (prefers-reduced-motion: reduce) {
        #statusbar .uno-cloud-activity-track i {
          animation: none;
          width: 70%;
          opacity: .8;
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
    <span class="uno-cloud-activity-label"></span>
    <span class="uno-cloud-activity-track">
      <i></i>
    </span>
  `;

  const spacer = footer.querySelector(".spacer");

  footer.insertBefore(el, spacer || null);

  cloudActivityElement = el;

  return el;
}

function showCloudActivity(label, state = "busy") {

  clearTimeout(cloudActivityHideTimer);

  const el = ensureCloudActivityElement();

  if (!el) return;

  const text = el.querySelector(
    ".uno-cloud-activity-label"
  );

  const track = el.querySelector(
    ".uno-cloud-activity-track"
  );

  if (text) text.textContent = label;

  if (track) {
    track.hidden = state !== "busy";
  }

  el.dataset.state = state;
  el.hidden = false;
}

function finishCloudActivity(
  label,
  state = "done",
  delay = 2800
) {

  showCloudActivity(label, state);

  const el = cloudActivityElement;

  if (!el) return;

  cloudActivityHideTimer = setTimeout(() => {

    if (cloudActivityElement === el) {
      el.hidden = true;
    }

  }, delay);
}


// ================================================
// NOTIFICATIONS
// ================================================

function setNotice(message) {

  const status = $("status");

  if (status) {
    status.textContent = message;
  }
}

function closeMenu() {

  if (menu) {
    menu.hidden = true;
  }

  if (button) {
    button.setAttribute("aria-expanded", "false");
  }
}

function describeError(error) {

  const code = error?.code || "";

  const messages = {

    "auth/unauthorized-domain":
      "Ce domaine n'est pas autorisé dans Firebase Authentication.",

    "auth/operation-not-allowed":
      "La connexion Google n'est pas activée.",

    "auth/popup-blocked":
      "La fenêtre Google a été bloquée par le navigateur.",

    "auth/popup-closed-by-user":
      "La connexion Google a été annulée.",

    "auth/network-request-failed":
      "Connexion Internet indisponible.",

    "auth/invalid-api-key":
      "La configuration Firebase est invalide.",

    "auth/too-many-requests":
      "Trop de tentatives. Réessaie plus tard.",

    "permission-denied":
      "Firestore refuse l'accès. Vérifie les règles Firestore.",

    "unavailable":
      "Le service Firebase est momentanément indisponible."
  };

  return messages[code] ||
    error?.message ||
    "Une erreur Firebase inconnue s'est produite.";
}


// ================================================
// SYNCHRONISATION DE LA SESSION GOOGLE
// ================================================

function dispatchAuthState(user) {

  window.dispatchEvent(
    new CustomEvent("uno-auth-state-changed", {
      detail: {
        ready: authInitialized,

        user: user ? {
          uid: user.uid,
          displayName: user.displayName || "",
          email: user.email || "",
          photoURL: user.photoURL || ""
        } : null
      }
    })
  );
}

function renderUser(user) {

  currentUser = user || null;

  const connected = Boolean(currentUser);
  const photo = connected
    ? currentUser.photoURL || ""
    : "";

  if (button && menu) {

    if (icon) {
      icon.hidden = Boolean(photo);
    }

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
  }

  dispatchAuthState(currentUser);
}

const persistenceReady = setPersistence(
  auth,
  browserLocalPersistence
).catch((error) => {

  console.warn(
    "UNO Studio : persistance locale non disponible.",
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

const authReady = (async () => {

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

authReady.then(() => {

  getRedirectResult(auth).catch((error) => {

    console.error(
      "UNO Studio — retour Google :",
      error
    );

    setNotice(describeError(error));
  });

}).catch((error) => {

  console.error(
    "UNO Studio — initialisation Firebase :",
    error
  );

  setNotice(describeError(error));
});

async function getCurrentUserAsync() {

  await authReady;

  const latest = auth.currentUser || null;

  if ((currentUser?.uid || null) !== (latest?.uid || null)) {

    currentUser = latest;

    projectListCache.clear();

    renderUser(latest);
  }

  return latest;
}


// ================================================
// CONNEXION GOOGLE
// ================================================

function startGooglePopup(sourceButton = button) {

  if (!sourceButton) {

    return Promise.reject(
      new Error("Bouton de connexion introuvable.")
    );
  }

  sourceButton.disabled = true;

  setNotice("Ouverture de la connexion Google…");

  let popupOperation;

  try {

    popupOperation = signInWithPopup(auth, provider);

  } catch (error) {

    sourceButton.disabled = false;

    setNotice(describeError(error));

    return Promise.reject(error);
  }

  return popupOperation.then((result) => {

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

    if (
      error?.code === "auth/popup-blocked" ||
      error?.code === "auth/operation-not-supported-in-this-environment"
    ) {

      await signInWithRedirect(auth, provider);

      return null;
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

  authReady.then(
    () => {
      button.disabled = false;
    },
    () => {
      button.disabled = false;
    }
  );

  button.addEventListener("click", () => {

    if (!authInitialized || !currentUser) {

      startGooglePopup(button).catch(() => {});

      return;
    }

    const open = menu ? menu.hidden : false;

    if (menu) menu.hidden = !open;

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

  if (event.key === "Escape") {
    closeMenu();
  }
});


// ================================================
// CLOUD FIRESTORE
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

  return value?.toDate
    ? value.toDate().getTime()
    : 0;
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


// ================================================
// ENREGISTRER UN PROJET DANS LE CLOUD
// ================================================

async function saveProject(projectId, projectName, data) {

  showCloudActivity("Enregistrement Google…", "busy");

  try {

    const user = await getCurrentUserAsync();

    if (!user) {

      throw new Error(
        "Aucun compte Google actif. Connecte-toi avant d'enregistrer."
      );
    }

    const serialized = JSON.stringify(data);

    const bytes = new TextEncoder()
      .encode(serialized)
      .length;

    if (bytes > 850000) {

      throw new Error(
        "Projet trop volumineux pour Firestore (850 Ko maximum). Télécharge une copie .unostudio."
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

    // Enregistrement atomique des données et de l'index.
    // Les autres appareils peuvent retrouver le projet dès la confirmation.

    const batch = writeBatch(db);

    batch.set(projectRef, {

      name: nameValue,

      data,

      nodes: nodeCount,

      updatedAt: now,

      ...(projectId ? {} : {
        createdAt: now
      })

    }, { merge: true });

    batch.set(indexRef, {

      name: nameValue,

      nodes: nodeCount,

      updatedAt: now,

      ...(projectId ? {} : {
        createdAt: now
      })

    }, { merge: true });

    await batch.commit();

    projectListCache.delete(user.uid);

    finishCloudActivity(
      "Enregistré",
      "done",
      3000
    );

    return {
      id: projectRef.id,
      uid: user.uid
    };

  } catch (error) {

    finishCloudActivity(
      "Échec cloud",
      "error",
      4500
    );

    throw error;
  }
}


// ================================================
// LISTE DES PROJETS — CHARGEMENT RAPIDE
// ================================================

async function listProjects(options = {}) {

  showCloudActivity("Chargement Google…", "busy");

  try {

    const user = await getCurrentUserAsync();

    if (!user) {

      throw new Error(
        "Aucun compte Google connecté."
      );
    }

    const force = Boolean(options && options.force);

    const cached = projectListCache.get(user.uid);

    if (
      !force &&
      cached &&
      Date.now() - cached.at < 1800
    ) {

      finishCloudActivity(
        "Projets à jour",
        "done",
        1800
      );

      return cached.items;
    }

    // UNE SEULE REQUÊTE SERVEUR pour la liste habituelle.
    // Les documents projectIndex ne contiennent que les résumés légers.

    const indexQuery = query(
      projectIndexCollection(user.uid),
      limit(200)
    );

    let indexSnapshot;

    try {

      indexSnapshot = await getDocsFromServer(
        indexQuery
      );

    } catch (serverError) {

      // En cas de panne réseau, utiliser éventuellement
      // la copie déjà disponible dans le cache du navigateur.

      if (
        ![
          "unavailable",
          "deadline-exceeded",
          "network-request-failed"
        ].includes(serverError?.code)
      ) {
        throw serverError;
      }

      indexSnapshot = await getDocs(indexQuery);

      showCloudActivity(
        "Copie en cache…",
        "busy"
      );
    }

    let items = indexSnapshot.docs

      .map(mapProjectSummary)

      .sort(
        (a, b) => b.updatedMillis - a.updatedMillis
      );


    // ANCIENS PROJETS
    // Si l'index est vide, rechercher les projets créés avant
    // la mise en place de cet index rapide.

    if (!items.length) {

      let legacySnapshot;

      try {

        legacySnapshot = await getDocsFromServer(
          query(
            projectsCollection(user.uid),
            limit(200)
          )
        );

      } catch (serverError) {

        if (
          ![
            "unavailable",
            "deadline-exceeded",
            "network-request-failed"
          ].includes(serverError?.code)
        ) {
          throw serverError;
        }

        legacySnapshot = await getDocs(
          query(
            projectsCollection(user.uid),
            limit(200)
          )
        );
      }

      items = legacySnapshot.docs

        .map(mapProjectSummary)

        .sort(
          (a, b) => b.updatedMillis - a.updatedMillis
        );

      // Réparer les index en arrière-plan.
      // Cela ne bloque pas l'affichage de Mes projets.

      if (legacySnapshot.docs.length) {

        const legacyDocs = legacySnapshot.docs;

        void (async () => {

          try {

            for (
              let offset = 0;
              offset < legacyDocs.length;
              offset += 400
            ) {

              const batch = writeBatch(db);

              for (
                const item of legacyDocs.slice(
                  offset,
                  offset + 400
                )
              ) {

                const value = item.data();

                batch.set(
                  doc(
                    projectIndexCollection(user.uid),
                    item.id
                  ),
                  {
                    name: String(
                      value.name ||
                      value.project ||
                      "Projet sans nom"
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

                    ...(value.createdAt ? {
                      createdAt: value.createdAt
                    } : {})

                  },
                  { merge: true }
                );
              }

              await batch.commit();
            }

          } catch (migrationError) {

            console.warn(
              "UNO Studio : migration de l'index cloud reportée.",
              migrationError
            );
          }

        })();
      }
    }

    projectListCache.set(user.uid, {

      at: Date.now(),

      items

    });

    finishCloudActivity(
      "Projets à jour",
      "done",
      1800
    );

    return items;

  } catch (error) {

    finishCloudActivity(
      "Chargement impossible",
      "error",
      4500
    );

    throw error;
  }
}


// ================================================
// OUVRIR UN PROJET
// ================================================

async function loadProject(projectId) {

  showCloudActivity(
    "Ouverture du projet…",
    "busy"
  );

  try {

    const user = await getCurrentUserAsync();

    if (!user) {

      throw new Error(
        "Aucun compte Google connecté."
      );
    }

    // Lecture directe d'un seul projet.
    // On ne télécharge pas les autres fichiers.

    const snapshot = await getDoc(
      doc(
        db,
        "users",
        user.uid,
        "projects",
        projectId
      )
    );

    if (!snapshot.exists()) {

      finishCloudActivity(
        "Projet introuvable",
        "error",
        3500
      );

      return null;
    }

    finishCloudActivity(
      "Projet ouvert",
      "done",
      1800
    );

    return {
      id: snapshot.id,
      ...snapshot.data()
    };

  } catch (error) {

    finishCloudActivity(
      "Ouverture impossible",
      "error",
      4500
    );

    throw error;
  }
}


// ================================================
// SUPPRIMER UN PROJET
// ================================================

async function deleteProject(projectId) {

  const user = await getCurrentUserAsync();

  if (!user) {

    throw new Error(
      "Aucun compte Google connecté."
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

  finishCloudActivity(
    "Projet supprimé",
    "done",
    1800
  );
}


// ================================================
// API UTILISÉE PAR UNO STUDIO
// ================================================

window.UnoCloud = {

  ready: authReady,

  getCurrentUser: () => (
    authInitialized
      ? auth.currentUser
      : currentUser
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

  showActivity: (label) => {
    showCloudActivity(
      label || "Synchronisation…",
      "busy"
    );
  },

  finishActivity: (label) => {
    finishCloudActivity(
      label || "Terminé",
      "done"
    );
  },

  invalidateProjects: (uid) => {

    if (uid) {
      projectListCache.delete(uid);
    } else {
      projectListCache.clear();
    }
  }
};
