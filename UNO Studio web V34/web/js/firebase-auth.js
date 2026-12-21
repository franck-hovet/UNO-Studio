// UNO Studio V34 — connexion Google + sauvegarde privée des projets avec Cloud Firestore.
// Aucun secret de service n'est utilisé côté navigateur. L'accès aux projets est protégé par les règles Firestore.
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import {
  getAuth, GoogleAuthProvider, onAuthStateChanged, setPersistence,
  browserLocalPersistence, signInWithPopup, signInWithRedirect,
  getRedirectResult, signOut
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";
import {
  getFirestore, collection, doc, setDoc, getDoc, getDocs, deleteDoc, serverTimestamp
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
let currentUser = null;
let firstAuthState = true;
let resolveAuthReady;
const ready = new Promise((resolve) => { resolveAuthReady = resolve; });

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
    "auth/unauthorized-domain": "Ce domaine n'est pas autorisé dans Firebase Authentication. Vérifie franck-hovet.github.io.",
    "auth/operation-not-allowed": "La connexion Google n'est pas activée dans Firebase Authentication.",
    "auth/popup-blocked": "La fenêtre Google a été bloquée. Autorise les fenêtres pop-up ou réessaie.",
    "auth/network-request-failed": "Connexion Internet indisponible. Réessaie.",
    "auth/invalid-api-key": "La configuration Firebase (clé API) est invalide.",
    "auth/too-many-requests": "Trop de tentatives. Réessaie un peu plus tard.",
    "permission-denied": "Firestore refuse l'accès. Crée la base Cloud Firestore et publie les règles indiquées dans le fichier firestore.rules.",
    "failed-precondition": "Cloud Firestore n'est pas encore initialisé ou une configuration manque dans Firebase Console.",
    "unavailable": "Le service Firebase est momentanément indisponible. Réessaie."
  };
  return messages[code] || error?.message || "Une erreur Firebase inconnue s'est produite.";
}

function renderUser(user) {
  currentUser = user || null;
  if (!button || !menu) return;
  const connected = Boolean(currentUser);
  if (icon) icon.hidden = connected && Boolean(currentUser.photoURL);
  if (avatar) {
    avatar.hidden = !connected || !currentUser.photoURL;
    if (connected && currentUser.photoURL) avatar.src = currentUser.photoURL;
    else avatar.removeAttribute("src");
  }
  if (menuAvatar) {
    menuAvatar.hidden = !connected || !currentUser.photoURL;
    if (connected && currentUser.photoURL) menuAvatar.src = currentUser.photoURL;
    else menuAvatar.removeAttribute("src");
  }
  if (initial) {
    initial.hidden = !connected || Boolean(currentUser.photoURL);
    initial.textContent = (currentUser?.displayName || currentUser?.email || "U").trim().charAt(0).toUpperCase();
  }
  if (connected) {
    const displayName = currentUser.displayName || currentUser.email || "Compte Google";
    if (name) name.textContent = displayName;
    if (email) email.textContent = currentUser.email || "";
    button.title = `${displayName}${currentUser.email ? " — " + currentUser.email : ""}`;
    button.setAttribute("aria-label", `Compte Google : ${displayName}`);
  } else {
    if (name) name.textContent = "Aucun compte connecté";
    if (email) email.textContent = "Connecte-toi pour sauvegarder tes projets dans le cloud.";
    button.title = "Se connecter avec Google";
    button.setAttribute("aria-label", "Se connecter avec Google");
    closeMenu();
  }
  window.dispatchEvent(new CustomEvent("uno-auth-state-changed", {
    detail: { user: connected ? { uid: currentUser.uid, displayName: currentUser.displayName, email: currentUser.email, photoURL: currentUser.photoURL } : null }
  }));
}

const persistenceReady = setPersistence(auth, browserLocalPersistence).catch((error) => {
  console.warn("UNO Studio : la persistance Firebase n'a pas pu être définie.", error);
});

onAuthStateChanged(auth, (user) => {
  renderUser(user);
  if (firstAuthState) {
    firstAuthState = false;
    resolveAuthReady(user || null);
  }
}, (error) => {
  console.error("UNO Studio — état d'authentification :", error);
  if (firstAuthState) { firstAuthState = false; resolveAuthReady(null); }
  setNotice(describeError(error));
});
getRedirectResult(auth).catch((error) => {
  console.error("UNO Studio — retour de connexion Google :", error);
  setNotice(describeError(error));
});

function isMobileDevice() {
  return window.matchMedia("(max-width: 900px)").matches || /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
}

async function signIn() {
  await persistenceReady;
  if (isMobileDevice()) {
    await signInWithRedirect(auth, provider);
    return null; // le navigateur revient ensuite sur UNO Studio.
  }
  const result = await signInWithPopup(auth, provider);
  return result.user;
}

async function switchAccount() {
  // Firebase Auth garde une seule session active ; prompt=select_account affiche les comptes Google mémorisés.
  await persistenceReady;
  if (isMobileDevice()) await signInWithRedirect(auth, provider);
  else await signInWithPopup(auth, provider);
}

if (button) {
  button.addEventListener("click", async () => {
    if (!currentUser) {
      button.disabled = true;
      try { await signIn(); }
      catch (error) { console.error("UNO Studio — connexion Google :", error); setNotice(describeError(error)); }
      finally { button.disabled = false; }
      return;
    }
    const open = menu.hidden;
    menu.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
  });
}

if (switchButton) {
  switchButton.addEventListener("click", async () => {
    switchButton.disabled = true;
    try { closeMenu(); await switchAccount(); }
    catch (error) { console.error("UNO Studio — changement de compte :", error); setNotice(describeError(error)); }
    finally { switchButton.disabled = false; }
  });
}

if (signOutButton) {
  signOutButton.addEventListener("click", async () => {
    signOutButton.disabled = true;
    try { await signOut(auth); closeMenu(); setNotice("Déconnexion du compte Google effectuée."); }
    catch (error) { console.error("UNO Studio — déconnexion :", error); setNotice(describeError(error)); }
    finally { signOutButton.disabled = false; }
  });
}

document.addEventListener("pointerdown", (event) => {
  if (menu && !menu.hidden && !menu.contains(event.target) && !button?.contains(event.target)) closeMenu();
});
document.addEventListener("keydown", (event) => { if (event.key === "Escape") closeMenu(); });

// Les projets sont rangés dans users/{UID}/projects/{projectId}.
// Les règles Firestore fournies avec ce patch empêchent un compte d'accéder aux projets d'un autre.
function projectsCollection(uid) { return collection(db, "users", uid, "projects"); }

async function saveProject(projectId, projectName, data) {
  const user = auth.currentUser;
  if (!user) throw new Error("Connecte-toi avec Google avant d'enregistrer dans le cloud.");
  const serialized = JSON.stringify(data);
  const bytes = new TextEncoder().encode(serialized).length;
  if (bytes > 850000) throw new Error("Ce projet est trop volumineux pour un seul document cloud (limite de sécurité : 850 Ko). Télécharge une copie .unostudio.");
  const ref = projectId ? doc(db, "users", user.uid, "projects", projectId) : doc(projectsCollection(user.uid));
  const payload = {
    name: String(projectName || "Mon projet").slice(0, 120),
    data,
    nodes: Array.isArray(data.nodes) ? data.nodes.length : 0,
    updatedAt: serverTimestamp()
  };
  if (!projectId) payload.createdAt = serverTimestamp();
  await setDoc(ref, payload, { merge: true });
  return { id: ref.id };
}

async function listProjects() {
  const user = auth.currentUser;
  if (!user) return [];
  const snapshot = await getDocs(projectsCollection(user.uid));
  return snapshot.docs.map((item) => {
    const value = item.data();
    const stamp = value.updatedAt?.toDate ? value.updatedAt.toDate() : null;
    return {
      id: item.id,
      name: value.name || "Projet sans nom",
      nodes: Number(value.nodes) || 0,
      updatedMillis: stamp ? stamp.getTime() : 0,
      date: stamp ? stamp.toLocaleString("fr-FR") : "Enregistrement récent"
    };
  }).sort((a, b) => b.updatedMillis - a.updatedMillis);
}

async function loadProject(projectId) {
  const user = auth.currentUser;
  if (!user) throw new Error("Connecte-toi avec Google pour ouvrir tes projets cloud.");
  const snapshot = await getDoc(doc(db, "users", user.uid, "projects", projectId));
  return snapshot.exists() ? { id: snapshot.id, ...snapshot.data() } : null;
}

async function deleteProject(projectId) {
  const user = auth.currentUser;
  if (!user) throw new Error("Connecte-toi avec Google pour supprimer un projet cloud.");
  await deleteDoc(doc(db, "users", user.uid, "projects", projectId));
}

window.UnoCloud = {
  ready,
  getCurrentUser: () => auth.currentUser,
  signIn,
  saveProject,
  listProjects,
  loadProject,
  deleteProject,
  describeError
};
