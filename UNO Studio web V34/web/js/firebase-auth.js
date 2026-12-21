// Connexion Google de UNO Studio V34 — Firebase Authentication (SDK modulaire CDN).
// Ce module est indépendant de l'éditeur : il ne modifie ni les blocs ni les projets locaux.
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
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
const provider = new GoogleAuthProvider();
provider.setCustomParameters({ prompt: "select_account" });

const $ = (id) => document.getElementById(id);
const button = $("btn-google-auth");
const label = $("google-auth-label");
const mark = $("google-auth-mark");
const avatar = $("google-auth-avatar");
const menu = $("google-auth-menu");
const menuAvatar = $("google-auth-menu-avatar");
const initial = $("google-auth-initial");
const name = $("google-auth-name");
const email = $("google-auth-email");
const signOutButton = $("btn-google-signout");

if (button && label && menu && signOutButton) {
  let currentUser = null;

  function setNotice(message) {
    const status = $("status");
    if (status) status.textContent = message;
  }

  function showAuthError(error) {
    const code = error?.code || "";
    const messages = {
      "auth/unauthorized-domain": "Domaine non autorisé dans Firebase Authentication. Vérifie franck-hovet.github.io.",
      "auth/operation-not-allowed": "La connexion Google n'est pas activée dans Firebase Authentication.",
      "auth/popup-blocked": "La fenêtre Google a été bloquée par le navigateur.",
      "auth/network-request-failed": "Connexion Internet indisponible. Réessaie.",
      "auth/invalid-api-key": "La configuration Firebase (clé API) est invalide.",
      "auth/too-many-requests": "Trop de tentatives. Réessaie un peu plus tard."
    };
    console.error("UNO Studio — erreur Firebase Authentication :", error);
    setNotice(messages[code] || "La connexion Google a échoué. Vérifie la configuration Firebase puis réessaie.");
  }

  function closeMenu() {
    menu.hidden = true;
    button.setAttribute("aria-expanded", "false");
  }

  function updateUser(user) {
    currentUser = user;
    const connected = Boolean(user);
    mark.hidden = connected;
    avatar.hidden = !connected || !user.photoURL;
    menuAvatar.hidden = !connected || !user.photoURL;
    initial.hidden = !connected || Boolean(user.photoURL);

    if (connected) {
      const displayName = user.displayName || user.email || "Compte Google";
      const firstName = displayName.trim().split(/\s+/)[0] || "Compte";
      label.textContent = firstName;
      name.textContent = displayName;
      email.textContent = user.email || "";
      initial.textContent = firstName.charAt(0).toUpperCase();
      const title = `${displayName}${user.email ? " — " + user.email : ""}`;
      button.title = `${title}. Cliquer pour gérer le compte.`;

      if (user.photoURL) {
        avatar.src = user.photoURL;
        menuAvatar.src = user.photoURL;
      } else {
        avatar.removeAttribute("src");
        menuAvatar.removeAttribute("src");
      }

      setNotice(`Connecté avec Google : ${user.email || displayName}`);
    } else {
      label.textContent = "Connexion Google";
      button.title = "Se connecter avec Google";
      closeMenu();
    }
  }

  const persistenceReady = setPersistence(auth, browserLocalPersistence).catch((error) => {
    console.warn("UNO Studio : la persistance locale Firebase n'a pas pu être définie.", error);
  });

  // Récupère proprement une éventuelle connexion terminée par redirection.
  getRedirectResult(auth).catch(showAuthError);
  onAuthStateChanged(auth, updateUser, showAuthError);

  button.addEventListener("click", async () => {
    if (currentUser) {
      const willOpen = menu.hidden;
      menu.hidden = !willOpen;
      button.setAttribute("aria-expanded", String(willOpen));
      return;
    }

    button.disabled = true;
    label.textContent = "Connexion…";

    try {
      await persistenceReady;
      await signInWithPopup(auth, provider);
    } catch (error) {
      // Si le navigateur interdit les fenêtres secondaires,
      // on bascule vers la redirection Google.
      if (
        error?.code === "auth/popup-blocked" ||
        error?.code === "auth/operation-not-supported-in-this-environment"
      ) {
        try {
          await signInWithRedirect(auth, provider);
          return;
        } catch (redirectError) {
          showAuthError(redirectError);
        }
      } else if (
        error?.code === "auth/popup-closed-by-user" ||
        error?.code === "auth/cancelled-popup-request"
      ) {
        setNotice("Connexion Google annulée.");
      } else {
        showAuthError(error);
      }
    } finally {
      button.disabled = false;
      if (!currentUser) label.textContent = "Connexion Google";
    }
  });

  signOutButton.addEventListener("click", async () => {
    signOutButton.disabled = true;

    try {
      await signOut(auth);
      closeMenu();
      setNotice("Déconnexion du compte Google effectuée.");
    } catch (error) {
      showAuthError(error);
    } finally {
      signOutButton.disabled = false;
    }
  });

  document.addEventListener("pointerdown", (event) => {
    if (!menu.hidden && !menu.contains(event.target) && !button.contains(event.target)) {
      closeMenu();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeMenu();
  });
}
