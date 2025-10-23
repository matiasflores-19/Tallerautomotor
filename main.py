import cv2
import pytesseract
import time
from ocr import detectar_patente
from db import buscar_vehiculo, agregar_vehiculo

pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

print("📷 Iniciando cámara...")
cap = cv2.VideoCapture(0)
cv2.namedWindow("Cámara - Taller Mecánico", cv2.WINDOW_NORMAL)

ultima_patente = None
ultima_deteccion = 0
tiempo_espera = 5  # segundos de cooldown para la misma patente

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ No se pudo acceder a la cámara")
        break

    # Redimensionar para acelerar OCR
    frame = cv2.resize(frame, (600, int(frame.shape[0] * 600 / frame.shape[1])))

    # Detectar patente
    patente = detectar_patente(frame)
    
    if patente:
        ahora = time.time()
        if patente != ultima_patente or (ahora - ultima_deteccion) > tiempo_espera:
            ultima_patente = patente
            ultima_deteccion = ahora
            print("🚗 Patente detectada:", patente)
            
            registro = buscar_vehiculo(patente)
            if registro:
                info = f"Dueño: {registro[2]} | Vehículo: {registro[3]} | Falla: {registro[4]} | Email: {registro[5]}"
                print("✅ Vehículo ya registrado:", info)
                # Mostrar en ventana
                cv2.putText(frame, f"{patente}: {info}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            else:
                print("🆕 Patente no registrada. Complete los datos:")
                duenio = input("Nombre del dueño: ")
                vehiculo = input("Modelo del vehículo: ")
                falla = input("Falla del vehículo: ")
                email = input("Email: ")
                agregar_vehiculo(patente, duenio, vehiculo, falla, email)
                print("📌 Datos guardados correctamente.")
                cv2.putText(frame, f"{patente}: {duenio} | {vehiculo}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    cv2.imshow("Cámara - Taller Mecánico", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("✅ Cámara cerrada correctamente")
