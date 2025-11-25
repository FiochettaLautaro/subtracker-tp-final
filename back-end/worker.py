import threading
import time
import requests

# Acá guardamos el valor del dólar. Todos los hilos leen de acá.
dolar_blue_venta = 1100.0 

# --- SINCRONIZACIÓN (Mutex) ---
# Este "candado" evita que leamos el valor justo cuando se está escribiendo.
dolar_lock = threading.Lock() 

def fetch_dolar_price():
    """Esta función corre en un Hilo separado (Daemon Thread)"""
    global dolar_blue_venta
    print("🔄 [HILO WORKER] Iniciando monitor de dólar...")
    
    while True:
        try:
            # Consultamos API externa (Simulamos espera de red)
            response = requests.get("https://dolarapi.com/v1/dolares/blue", timeout=1)
            
            if response.status_code == 200:
                data = response.json()
                nuevo_valor = float(data['venta'])
                
                # SECCIÓN CRÍTICA (Bloqueamos para escribir)
                with dolar_lock:
                    dolar_blue_venta = nuevo_valor
                
                print(f"💰 [HILO WORKER] Dólar actualizado: ${dolar_blue_venta}")
            
        except Exception as e:
            print(f"⚠️ [HILO WORKER] Error de conexión: {e}")
        
        #  Dormimos el hilo X segundos (ej: 60 seg) para no saturar
        time.sleep(60)

def start_background_worker():
    """Función para arrancar el hilo desde el main"""
    t = threading.Thread(target=fetch_dolar_price, daemon=True)
    t.start()