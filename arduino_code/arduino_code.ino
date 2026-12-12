#include <Servo.h>

Servo servoBase;

const int pinServoBase = 9;
const int minimo = 20;
const int maximo = 160;
int posicion = 90;

void setup() {
    Serial.begin(115200);     // debe coincidir con baudrate en config.yaml
    Serial.setTimeout(10);
    servoBase.attach(pinServoBase);
    servoBase.write(posicion);
    delay(1000);
}

void loop() {
    if (Serial.available() > 0) {
        String linea = Serial.readStringUntil('\n');
        linea.trim();

        // Formato esperado: A<grados>, por ejemplo A90
        if (linea.length() > 1 && toupper(linea.charAt(0)) == 'A') {
            posicion = constrain(linea.substring(1).toInt(), minimo, maximo);
            servoBase.write(posicion);
        }
    }
}
