# 🔧 IoT Device Simulator

Simulador Python para dispositivos IoT que envía eventos al backend de seguridad.

## 🚀 Configuración Rápida

### 1. Crear y activar entorno virtual
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Ejecutar simulador
```bash
# Simulación básica (usa duración del .env)
python device_simulator.py

# Simulación personalizada
python device_simulator.py --duration 10 --verbose

# Solo probar conexión
python api_client.py --test connection
```

## 🌐 Variables de Entorno

### Configuración del Backend
- `IOT_BACKEND_URL`: URL del backend

### Configuración de Dispositivos
- `IOT_DEVICE_ID`: ID del dispositivo principal
- `IOT_DEVICE_NAME`: Nombre del dispositivo
- `IOT_DEVICE_TYPE`: Tipo (ACCESS_CONTROL)
- `IOT_DEVICE_API_KEY`: API Key del dispositivo (obtienes esto al registrarlo)
- `IOT_DEVICE_LOCATION`: Ubicación del dispositivo

### Configuración de Tarjetas
- `IOT_AUTHORIZED_CARDS`: Tarjetas autorizadas (separadas por comas)
- `IOT_UNAUTHORIZED_CARDS`: Tarjetas no autorizadas para pruebas

### Configuración de Simulación
- `IOT_SIMULATION_DURATION_MINUTES`: Duración por defecto
- `IOT_HEARTBEAT_INTERVAL_SECONDS`: Intervalo de heartbeats
- `IOT_ACCESS_FREQUENCY_MIN_SECONDS`: Frecuencia mínima de accesos
- `IOT_ACCESS_FREQUENCY_MAX_SECONDS`: Frecuencia máxima de accesos
- `IOT_ATTACK_FREQUENCY_MIN_MINUTES`: Frecuencia mínima de ataques
- `IOT_ATTACK_FREQUENCY_MAX_MINUTES`: Frecuencia máxima de ataques

## 📱 Tipos de Dispositivos

### 🚪 ACCESS_CONTROL
- Simula lectores de tarjetas
- Eventos de entrada/salida
- 85% autorizados, 15% denegados
- Control de acceso principal del sistema

### 🔴 MALICIOUS
- Simula ataques reales:
  - Fuerza bruta de tarjetas
  - DoS con requests rápidos
  - Inyección de datos maliciosos
  - Registro no autorizado
  - Emula diferentes vectores de ataque

## 🛡️ Características de Seguridad

### Cifrado de Datos
```python
from crypto_utils import encrypt_payload, create_secure_payload

# Cifrar payload
encrypted = encrypt_payload(data, api_key)

# Payload con integridad
secure_payload = create_secure_payload(device_id, data, api_key)
```

### API Client
```python
from api_client import IoTSecurityApiClient

client = IoTSecurityApiClient('http://localhost:8443', 'API_KEY')

# Enviar heartbeat
client.send_heartbeat({'status': 'online'})

# Enviar evento de acceso
client.send_access_event('ENTRY_ATTEMPT', {'card_id': '12345'})
```

## 📊 Patrones de Simulación

### Eventos Normales
- **Heartbeats**: Cada 30 segundos
- **Control de Acceso**: Cada 10-30 segundos

### Eventos Maliciosos
- **Ataques**: Cada 5-15 minutos
- **Patrones**: Fuerza bruta, DoS, inyección
- **Escalada**: Incrementa con el tiempo

## 🔧 Comandos Útiles

```bash
# Probar conexión al backend
python api_client.py --test connection --url http://localhost:8443

# Enviar heartbeat de prueba
python api_client.py --test heartbeat --api-key TU_API_KEY

# Enviar evento de prueba
python api_client.py --test event --api-key TU_API_KEY

# Simulación con logs detallados
python device_simulator.py --verbose --duration 15

# Usar configuración personalizada
python device_simulator.py --config my_config.json
```

## 📈 Métricas Monitoreadas

- ✅ **Heartbeats exitosos/fallidos**
- 🚪 **Eventos de acceso por resultado**
- 🚨 **Detección de anomalías**
- ⚡ **Tiempo de respuesta del backend**
- 🔒 **Intentos de autenticación**
- 🔴 **Patrones de ataque detectados**

## 🎯 Casos de Uso para Demo

### Escenario 1: Operación Normal
```bash
# Solo dispositivos legítimos
python device_simulator.py --duration 10
```

### Escenario 2: Ataque de Seguridad
```bash
# Incluir dispositivo malicioso en config.json
python device_simulator.py --duration 5 --verbose
```

### Escenario 3: Dispositivo Offline
```bash
# Detener simulador y observar alertas de dispositivos offline
```

## 🔍 Debugging

### Logs Detallados
```bash
python device_simulator.py --verbose
```

### Verificar API Keys
```bash
python api_client.py --test heartbeat --api-key TU_API_KEY
```

### Monitorear Tráfico
```bash
# En Linux/Mac
tcpdump -i lo0 port 8443

# En Windows
# Usar Wireshark en puerto 8443
```