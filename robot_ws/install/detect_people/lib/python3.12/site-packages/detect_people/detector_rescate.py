#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import time
import numpy as np

from vision_msgs.msg import Detection2DArray
from sensor_msgs.msg import Image
from geometry_msgs.msg import TransformStamped
import tf2_ros
from cv_bridge import CvBridge

class DetectorRescateJazzyNode(Node):
    def __init__(self):
        super().__init__('detector_rescate_node')
        
        self.bridge = CvBridge()
        self.mapa_profundidad = None

        # Suscripciones
        self.sub_detections = self.create_subscription(
            Detection2DArray, '/oak/nn/detections', self.detection_callback, 10)
            
        self.sub_depth = self.create_subscription(
            Image, '/oak/stereo/image_raw', self.depth_callback, 10)
            
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)
        
        # VARIABLES DE PERSISTENCIA TEMPORAL (Humo/Oclusión)
        self.ultima_posicion_valida = None
        self.ultimo_tiempo_detectado = 0.0
        self.tiempo_gracia_humo = 1.5  
        
        # LÓGICA DE CONFIRMACIÓN (Mínimo 2 fotogramas seguidos)
        self.contador_detecciones = 0
        self.umbral_confirmacion = 2  
        
        self.tf_timer = self.create_timer(0.1, self.publicar_tf_persistente)
        
        self.get_logger().info('=== SISTEMA DE RESCATE: ADAPTADO A JAZZY ACTIVO ===')
        self.get_logger().info('Filtro Delta-Z removido. Filtro de doble impacto activo.')

    def depth_callback(self, msg):
        try:
            self.mapa_profundidad = self.bridge.imgmsg_to_cv2(msg, desired_encoding='16UC1')
        except Exception as e:
            self.get_logger().error(f'Error profundidad: {str(e)}')

    def detection_callback(self, msg):
        if self.mapa_profundidad is None:
            return

        if not msg.detections:
            # Si el tópico publica pero está vacío, bajamos el contador
            if self.contador_detecciones > 0:
                self.contador_detecciones -= 1
            return

        # LOG DE CONTROL: Nos avisa que entran datos de la IA
        self.get_logger().info(f"Recibidas {len(msg.detections)} detecciones en este cuadro.")

        for detection in msg.detections:
            for result in detection.results:
                
                # --- IMPRESIÓN DIAGNÓSTICA CRUCIAL ---
                # Esto nos dirá exactamente cómo estructura Jazzy el objeto 'result'
                self.get_logger().info(f"Estructura del resultado -> ID: {getattr(result, 'id', 'No tiene ID')} | Score: {getattr(result, 'score', 'No score')}")
                
                clase_id = "desconocido"
                if hasattr(result, 'hypothesis'):
                    clase_id = getattr(result.hypothesis, 'class_id', getattr(result.hypothesis, 'id', 'obj'))
                elif hasattr(result, 'id'):
                    clase_id = result.id

                id_string = str(clase_id).lower().strip()
                
                # LOG DE CONTROL: Qué string final se evalúa
                self.get_logger().info(f"Evaluando clase filtrada: '{id_string}'")

                # Filtro flexible universal
                if id_string not in ['person', 'people', '15', '0']:
                    continue  

                # Extraer centro de la caja delimitadora
                pixel_x = int(detection.bbox.center.position.x)
                pixel_y = int(detection.bbox.center.position.y)

                alto, ancho = self.mapa_profundidad.shape
                if 0 <= pixel_x < ancho and 0 <= pixel_y < alto:
                    
                    rango = 7
                    ventana = self.mapa_profundidad[max(0, pixel_y-rango):min(alto, pixel_y+rango+1), 
                                                    max(0, pixel_x-rango):min(ancho, pixel_x+rango+1)]
                    valores_validos = ventana[ventana > 0]
                    
                    if valores_validos.size > 0:
                        distancia_mm = np.median(valores_validos)
                    else:
                        self.get_logger().warn("Píxeles de profundidad inválidos (ruido o fuera de rango)")
                        continue 

                    z_metros = distancia_mm / 1000.0

                    fov_h_rad = np.radians(69.0)
                    fov_v_rad = np.radians(54.0)
                    x_metros = (pixel_x - (ancho / 2.0)) * (2.0 * z_metros * np.tan(fov_h_rad / 2.0)) / ancho
                    y_metros = (pixel_y - (alto / 2.0)) * (2.0 * z_metros * np.tan(fov_v_rad / 2.0)) / alto

                    if 0.4 < z_metros < 4.20:
                        self.contador_detecciones += 1
                        
                        if self.contador_detecciones >= self.umbral_confirmacion:
                            self.ultima_posicion_valida = (x_metros, y_metros, z_metros)
                            self.ultimo_tiempo_detectado = time.time()
                            
                            self.get_logger().warn(
                                f'¡VÍCTIMA CONFIRMADA! -> Z: {z_metros:.2f}m | X: {x_metros:.2f}m | Y: {y_metros:.2f}m'
                            )
                            self.contador_detecciones = self.umbral_confirmacion

    def publicar_tf_persistente(self):
        if self.ultima_posicion_valida is None:
            return
            
        tiempo_transcurrido = time.time() - self.ultimo_tiempo_detectado
        
        if tiempo_transcurrido <= self.tiempo_gracia_humo:
            x, y, z = self.ultima_posicion_valida
            
            t = TransformStamped()
            t.header.stamp = self.get_clock().now().to_msg()
            t.header.frame_id = 'oak_rgb_camera_optical_frame'
            t.child_frame_id = 'victima_rescate'
            
            t.transform.translation.x = x
            t.transform.translation.y = y
            t.transform.translation.z = z
            
            # Corrección obligatoria de estabilidad para Jazzy (Cuaternión completo en 0,0,0,1)
            t.transform.rotation.x = 0.0
            t.transform.rotation.y = 0.0
            t.transform.rotation.z = 0.0
            t.transform.rotation.w = 1.0
            
            self.tf_broadcaster.sendTransform(t)
        else:
            self.ultima_posicion_valida = None
            self.contador_detecciones = 0 

def main(args=None):
    rclpy.init(args=args)
    node = DetectorRescateJazzyNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()

if __name__ == '__main__':
    main()