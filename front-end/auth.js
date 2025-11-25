/**
 * MÓDULO DE AUTENTICACIÓN
 * Manejo de Login con Google y sincronización con Backend.
 */

// Listener de Sesión
auth.onAuthStateChanged((user) => {
    if (user) {
        handleUserLogin(user);
    } else {
        document.getElementById('login-screen').style.display = 'block'; // Mostrar pantalla de login
        document.getElementById('dashboard').style.display = 'none'; // Ocultar dashboard
    }
});

// Botones del DOM
document.getElementById('btnLogin').addEventListener('click', () => { // Login con Google
    auth.signInWithPopup(provider)
        .then(result => handleUserLogin(result.user))
        .catch(err => alert("Error en el login: " + err.message));
});

document.getElementById('btnLogout').addEventListener('click', () => auth.signOut());

// Lógica de Login Backend
async function handleUserLogin(user) {
    const partes = (user.displayName || "Usuario").split(" ");
    
    const userData = { // Datos a enviar al backend
        uid: user.uid,
        email: user.email,
        nombre: partes[0] || "",
        apellido: partes[1] || "",
        fecha_nacimiento: null
    };

    try {
        const resp = await fetch(`${API_URL}/auth/google-login`, { // buscamos o creamos el usuario en el backend
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(userData)
        });

        if (resp.ok) { // si la respuesta es ok...
            const dbUser = await resp.json();
            currentUserUID = dbUser.uid; // Actualizamos la global
            showDashboard(user.displayName);
        }
    } catch (error) {
        console.error("Error Auth Backend:", error);
    }
}

function showDashboard(name) { // Mostrar el dashboard tras login exitoso
    document.getElementById('login-screen').style.display = 'none';
    document.getElementById('dashboard').style.display = 'block';
    document.getElementById('welcomeUser').innerText = `Hola, ${name}`;
    
    // Llamamos a las funciones del otro módulo (subscriptions.js)
    // Nota: Como cargamos los scripts en orden, el navegador ya las conocerá.
    if (typeof loadDolar === "function") loadDolar();
    if (typeof loadSubscriptions === "function") loadSubscriptions();
}