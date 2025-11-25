/**
 * MÓDULO DE SUSCRIPCIONES
 * Lógica de negocio: Dólar, CRUD de servicios y Pagos.
 */

// --- DÓLAR ---
async function loadDolar() {
    try {
        const res = await fetch(`${API_URL}/`);
        const data = await res.json();
        dolarGlobal = data.dolar_blue_actual;
        document.getElementById('dolarPrice').innerText = `$${dolarGlobal}`;
    } catch (e) { 
        console.error("Error dólar"); 
    }
}

// --- LISTADO ---
// EN frontend/js/subscriptions.js

async function loadSubscriptions() {
    if (!currentUserUID) return;

    try {
        const res = await fetch(`${API_URL}/suscripciones/${currentUserUID}`);
        const subs = await res.json();
        const list = document.getElementById('subsList');
        list.innerHTML = "";

        subs.forEach(sub => {
            // 1. DETERMINAR COLOR DE FONDO (Lógica semáforo)
            // Si ya terminó las cuotas O ya pagó este mes -> VERDE
            // Si debe -> ROJO
            let claseEstado = "sub-pendiente"; 
            let estadoTexto = "";

            // Lógica: Está al día si se pagó este mes O si es por cuotas y ya terminó
            const estaAlDia = sub.pagado_este_mes || (sub.cant_cuotas && sub.cuotas_pagadas >= sub.cant_cuotas);

            if (estaAlDia) {
                claseEstado = "sub-pagada";
            }

            // 2. PRECIO
            let precioDisplay = `<span class="badge bg-secondary">${sub.moneda} ${sub.monto_original}</span>`;
            if (sub.moneda === "USD" && dolarGlobal > 0) {
                const estimado = (sub.monto_original * dolarGlobal).toFixed(2);
                precioDisplay += ` <small class="text-success fw-bold ms-1">≈ $${estimado} ARS</small>`;
            }

            // 3. CUOTAS Y BOTÓN
            let infoCuotas = "", barraProgreso = "", botonPagar = ""; 

            if (sub.cant_cuotas && sub.cant_cuotas > 0) {
                const restantes = sub.cant_cuotas - sub.cuotas_pagadas;
                const porcentaje = (sub.cuotas_pagadas / sub.cant_cuotas) * 100;

                if (restantes > 0) {
                    infoCuotas = `<small class="text-info fw-bold">Cuota ${sub.cuotas_pagadas} de ${sub.cant_cuotas}</small>`;
                    barraProgreso = `<div class="progress mt-2" style="height: 5px;"><div class="progress-bar bg-info" style="width: ${porcentaje}%"></div></div>`;
                    
                    // Solo mostramos botón pagar si NO pagó este mes
                    if (!sub.pagado_este_mes) {
                        botonPagar = `<button class="btn btn-success btn-sm" onclick="pagarSuscripcion(${sub.id})">💰 Pagar</button>`;
                    } else {
                         botonPagar = `<span class="badge bg-success">✅ Mes Pago</span>`;
                    }
                } else {
                    infoCuotas = `<small class="text-success fw-bold">✅ Finalizado</small>`;
                    barraProgreso = `<div class="progress mt-2" style="height: 5px;"><div class="progress-bar bg-success" style="width: 100%"></div></div>`;
                }
            } else {
                // MENSUAL
                infoCuotas = `<small class="text-muted">Mensual</small>`;
                if (!sub.pagado_este_mes) {
                    botonPagar = `<button class="btn btn-success btn-sm" onclick="pagarSuscripcion(${sub.id})">💰 Pagar</button>`;
                } else {
                    botonPagar = `<span class="badge bg-success">✅ Mes Pago</span>`;
                }
            }

            // 4. RENDERIZADO CON CATEGORÍA E ICONO
            // Usamos sub.categoria.icon y sub.categoria.nombre
            list.innerHTML += `
                <li class="list-group-item ${claseEstado} mb-2 rounded shadow-sm">
                    <div class="d-flex justify-content-between align-items-center">
                        
                        <div class="d-flex align-items-center">
                            <div class="cat-icon" title="${sub.categoria.nombre}">
                                ${sub.categoria.icon}
                            </div>
                            <div>
                                <div class="fw-bold text-dark">${sub.nombre}</div>
                                ${precioDisplay}
                                <div class="mt-1">${infoCuotas}</div>
                            </div>
                        </div>

                        <div class="d-flex gap-2 align-items-center">
                            ${botonPagar}
                            <button class="btn btn-outline-primary btn-sm border-0" onclick='startEdit(${JSON.stringify(sub)})'>✏️</button>
                            <button class="btn btn-outline-danger btn-sm border-0" onclick="deleteSub(${sub.id})">🗑️</button>
                        </div>
                    </div>
                    ${barraProgreso}
                </li>
            `;
        });
    } catch (error) {
        console.error("Error cargando suscripciones:", error);
    }
}

// --- ACCIONES (Globales para que funcione el onclick del HTML) ---

window.pagarSuscripcion = async (id) => {
    if(!confirm("¿Pago del mes?")) return;
    try {
        const res = await fetch(`${API_URL}/suscripciones/${id}/pagar`, { method: "POST" }); // Llamada al backend para registrar pago
        const data = await res.json(); // respuesta del backend
        if (res.ok) { alert(`✅ Pago OK: ${data.estado_cuotas}`); loadSubscriptions(); } // recargar listado
        else { alert(`⚠️ ${data.detail}`); } // mostrar error si sucede
    } catch (e) { alert("Error conexión"); }
}; // pagarSuscripcion 

window.deleteSub = async (id) => {
    if (confirm("¿Borrar?")) { // confirmación
        await fetch(`${API_URL}/suscripciones/${id}`, { method: "DELETE" }); // llamada DELETE al backend
        loadSubscriptions(); // recargar listado
    }
};

// --- FORMULARIO ---
document.getElementById('formSub').addEventListener('submit', async (e) => { // guardar nueva o editar existente
    e.preventDefault(); 
    if (!currentUserUID) return; // seguridad. Si no hay usuario, no hacer nada.

    const idEdicion = document.getElementById('editSubId').value;
    const payload = { // datos a enviar
        id_categoria: 1,
        nombre: document.getElementById('svcName').value,
        monto_original: parseFloat(document.getElementById('svcPrice').value),
        moneda: document.getElementById('svcCurrency').value,
        frecuencia: document.getElementById('svcFreq').value,
        cant_cuotas: document.getElementById('svcCuotas').value ? parseInt(document.getElementById('svcCuotas').value) : null,
        fecha_inicio: new Date().toISOString().split('T')[0],
        dia_pago: 1
    };

    let url = `${API_URL}/suscripciones/?uid_google=${currentUserUID}`; // URL por defecto para crear
    let method = "POST";
    if (idEdicion) {
        url = `${API_URL}/suscripciones/${idEdicion}`; 
        method = "PUT";
    }

    await fetch(url, {
        method: method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload) // datos de la suscripción
    }); // llamada al backend
    
    resetForm(); 
    loadSubscriptions();// recargar listado
});

// UI Helpers
window.startEdit = (sub) => { // llenar el formulario con datos de la suscripción a editar
    document.getElementById('editSubId').value = sub.id;
    document.getElementById('svcName').value = sub.nombre;
    document.getElementById('svcPrice').value = sub.monto_original;
    document.getElementById('svcCurrency').value = sub.moneda;
    document.getElementById('svcFreq').value = sub.frecuencia;
    document.getElementById('svcCuotas').value = sub.cant_cuotas || "";
    
    document.getElementById('formTitle').innerText = "✏️ Editando";
    document.getElementById('btnSave').innerText = "Actualizar";
    document.getElementById('btnSave').classList.replace("btn-primary", "btn-warning");
    document.getElementById('btnCancelEdit').style.display = "inline-block";
};

document.getElementById('btnCancelEdit').addEventListener('click', resetForm);

function resetForm() {
    document.getElementById('formSub').reset(); // limpiar formulario
    document.getElementById('editSubId').value = "";
    document.getElementById('formTitle').innerText = "➕ Nueva Suscripción";
    document.getElementById('btnSave').innerText = "Guardar";
    document.getElementById('btnSave').classList.replace("btn-warning", "btn-primary");
    document.getElementById('btnCancelEdit').style.display = "none";
}