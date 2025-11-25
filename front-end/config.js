/**
 * CONFIGURACIÓN GLOBAL
 * Variables de estado y credenciales.
 */


// CONFIGURACIÓN FIREBASE

const firebaseConfig = {
    apiKey: "AIzaSyBkqiwxUUWwHhW86hrmn0TuRrTv8gxmeSM",
    authDomain: "substracker-1577a.firebaseapp.com",
    projectId: "substracker-1577a",
    storageBucket: "substracker-1577a.firebasestorage.app",
    messagingSenderId: "536222491692",
    appId: "1:536222491692:web:a9700df59b06e3c1c71d89",
    measurementId: "G-S0LJEXJ7JD"
};

// Inicializar servicios
firebase.initializeApp(firebaseConfig);
const auth = firebase.auth();
const provider = new firebase.auth.GoogleAuthProvider();

// CONSTANTES Y ESTADO GLOBAL

const API_URL = "http://127.0.0.1:8000";

// Variables globales (usamos 'var' o 'window.' explícito para asegurar acceso global)
var currentUserUID = null; 
var dolarGlobal = 0;