import cv2
import pytesseract
import re
import numpy as np

def preprocesar_imagen(frame):
    """Mejor preprocesamiento para patentes"""
    # Convertir a escala de grises
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Reducir ruido
    gray = cv2.bilateralFilter(gray, 11, 17, 17)
    
    # Mejorar contraste usando CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    gray = clahe.apply(gray)
    
    # Binarización adaptativa
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                  cv2.THRESH_BINARY, 11, 2)
    
    # Operaciones morfológicas para unir caracteres
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    
    return thresh

def detectar_patente(frame):
    try:
        # Preprocesar imagen
        processed = preprocesar_imagen(frame)
        
        # Configuraciones específicas para Tesseract
        configs = [
            '--psm 8 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
            '--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
            '--psm 11 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        ]
        
        # Intentar con diferentes configuraciones
        for config in configs:
            texto = pytesseract.image_to_string(processed, config=config)
            
            # Limpiar y buscar patentes
            texto_limpio = re.sub(r'[^A-Z0-9]', '', texto.upper())
            
            # Patrones para diferentes formatos de patentes
            patrones = [
                r'[A-Z]{2}[0-9]{3}[A-Z]{2}',      # AA123BB
                r'[A-Z]{3}[0-9]{3}',              # AAA123
                r'[A-Z]{2}[0-9]{3}[A-Z]{1}',      # AA123B
                r'[0-9]{3}[A-Z]{3}',              # 123AAA
                r'[A-Z]{1}[0-9]{3}[A-Z]{3}',      # A123AAA
            ]
            
            for patron in patrones:
                coincidencias = re.findall(patron, texto_limpio)
                if coincidencias and len(coincidencias[0]) >= 5:
                    return coincidencias[0]
        
        return None
        
    except Exception as e:
        print(f"❌ Error en OCR: {e}")
        return None

def mostrar_areas_interes(frame):
    """Función para debug: mostrar áreas donde se busca texto"""
    processed = preprocesar_imagen(frame)
    
    # Buscar contornos
    contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Dibujar rectángulos alrededor de contornos grandes
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w > 50 and h > 20:  # Típico de patentes
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    
    return frame
