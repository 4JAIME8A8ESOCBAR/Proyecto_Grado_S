#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import cv2
import os
import time
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException # <-- Importación corregida

class CapturadorDatasetNode(Node):
    def __init__(self):
        super().__init__('capturador_dataset_node')
        self.bridge = CvBridge()
        
        # Guardar el último frame recibido
        self.ultimo_frame = None
        
        # Ruta donde se guardarán las fotos (Escritorio)
        self.ruta_guardado = os.path.expanduser('~/Desktop/mi_dataset_rescate')
        
        # ASEGURAR QUE LA CARPETA EXISTA
        if not os.path.exists(self.ruta_guardado):
            os.makedirs(self.ruta_guardado)
            self.get_logger().info(f'Carpeta creada en: {self.ruta_guardado}')
            
        self.contador = 0

        # Suscripción al video de la OAK-D
        self.subscription = self.create_subscription(
            Image,
            '/oak/rgb/image_raw',
            self.image_callback,
            10)
            
        # TIMER: Crea un bucle a ~30 FPS (0.033 segundos) exclusivo para la interfaz visual de OpenCV
        self.timer = self.create_timer(0.033, self.ventana_callback)
            
        self.get_logger().info('=== CAPTURADOR DE DATASET ACTIVO ===')
        self.get_logger().info('Instrucciones: Haz clic sobre la ventana de video.')
        self.get_logger().info('Presiona [ESPACIO] para tomar una foto. Presiona [Q] para salir.')

    def image_callback(self, msg):
        try:
            # El callback solo convierte y actualiza la variable, no bloquea con ventanas
            self.ultimo_frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Error al convertir imagen: {str(e)}')

    def ventana_callback(self):
        # Si aún no ha llegado ningún frame de la cámara, no hacemos nada
        if self.ultimo_frame is None:
            return

        # Mostrar la imagen de forma fluida
        cv2.imshow("Capturador OAK-D - Vista Previa", self.ultimo_frame)
        
        # Esperasshr tecla por 1 milisegundo (suficiente para refrescar la ventana)
        key = cv2.waitKey(1) & 0xFF
        
        # Si presionas la barra espaciadora
        if key == ord(' '):
            self.contador += 1
            nombre_archivo = f"rescate_{int(time.time())}_{self.contador}.jpg"
            ruta_completa = os.path.join(self.ruta_guardado, nombre_archivo)
            
            # Guardar la captura actual
            cv2.imwrite(ruta_completa, self.ultimo_frame)
            self.get_logger().info(f'¡Foto {self.contador} guardada!: {nombre_archivo}')
            
        # Si presionas la tecla 'q'
        # Si presionas la tecla 'q'
        elif key == ord('q'):
            self.get_logger().info('Cerrando capturador de dataset de forma segura...')
            cv2.destroyAllWindows()
            # En lugar de rclpy.shutdown() directo, lanzamos una interrupción limpia
            raise KeyboardInterrupt

def main(args=None):
    rclpy.init(args=args)
    node = CapturadorDatasetNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        cv2.destroyAllWindows()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()