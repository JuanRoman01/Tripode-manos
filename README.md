# Trípode Inteligente Controlado por Gestos de la Mano

 Creamos un trípode con un servomotor que gira hacia el lado al que apunta la mano del usuario. El sistema captura video en tiempo real, detecta la mano con MediaPipe, calcula hacia dónde apunta el dedo índice, aplica un controlador PID y envía el ángulo a un Arduino por comunicación serial.
 
## Integrantes
 
 - Adam Garcia Romero 22760559
 - Juan Antonio Roman Castro 22760245
 
Docente: M.C. Carlos Andrés Villalobos Aranda
 
## Cómo funciona
 
1. La cámara (IP o webcam) se lee en un hilo aparte, para quedarse siempre con el fotograma más reciente.
2. El fotograma se redimensiona a 640x480 y se filtra con un filtro Gaussiano de 5x5.
3. MediaPipe Hands entrega 21 puntos clave de la mano.
4. El sistema comprueba que la mano apunta esto cuando el índice extendido y los otros tres dedos doblados, y calcula un error horizontal normalizado entre -1 y 1, con filtro exponencial y zona muerta.
5. Un controlador PID convierte el error en una velocidad angular y se actualiza el ángulo del servo.
6. El ángulo se envía al Arduino como una línea de texto (por ejemplo `A90`) a 115200 baudios.
7. La pantalla muestra el gesto detectado, el error, el ángulo del servo y los FPS.
 
## Requisitos
 
- **Python 3.10 a 3.12** (MediaPipe 0.10.14 no es compatible con versiones más nuevas).
- Una cámara: celular con una app de cámara IP, o una webcam.
- Arduino (con el IDE de Arduino instalado) y un servomotor.
- Fuente de 5 V para el servo, con tierra (GND) común con el Arduino.
 
## Conexiones
 
| Servomotor | Conexión |
|---|---|
| Señal | Pin 9 del Arduino |
| +5 V | Fuente externa de 5 V |
| GND | GND de la fuente y GND del Arduino |
 
El Arduino se conecta a la computadora por USB.
 
## Instalación
 
1. Clona el repositorio:
 
   ```
   git clone https://github.com/JuanRoman01/TripodeInteligente.git
   cd TripodeInteligente
   ```
 
2. (Recomendado) Crea y activa un entorno virtual:
 
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
 
3. Instala las dependencias:
 
   ```
   pip install -r requirements.txt
   ```
 
4. Sube el sketch al Arduino:
   - Abre `arduino_code/arduino_code.ino` en el IDE de Arduino.
   - Elige tu placa y el puerto en el menú Herramientas.
   - Cierra el Monitor Serie y haz clic en Subir.
 
## Configuración
 
Edita `config.yaml` antes de ejecutar:
 
| Parámetro | Descripción | Valor por defecto |
|---|---|---|
| `camera_url` | URL del stream de la cámara IP, o `0` para la webcam | `http://10.49.232.80:8080/video` |
| `serial_port` | Puerto del Arduino (el mismo que usa el IDE) | `COM7` |
| `baudrate` | Velocidad serial; debe coincidir con el sketch | `115200` |
| `deadzone` | Zona muerta del error normalizado | `0.35` |
| `suavizado_alpha` | Filtro exponencial (mayor es más reactivo) | `0.4` |
| `angulo_min`, `angulo_max` | Límites del servo en grados | `20`, `160` |
| `invertir_giro` | Cambia a `true` si el trípode gira al lado contrario | `false` |
| `pid` | Ganancias `kp`, `ki` y `kd` | `60`, `0`, `1` |
 
## Ejecución
 
```
python main.py
```
 
Con el índice extendido y los otros dedos doblados, apunta hacia un lado: el trípode gira hacia allí. Entre más claramente apuntes, más rápido gira. Con la mano abierta o sin mano, el servo se queda quieto. Presiona **ESC** para salir.
 
## Tecnologías
 
Python, OpenCV, MediaPipe, PySerial, PyYAML y Arduino.
 