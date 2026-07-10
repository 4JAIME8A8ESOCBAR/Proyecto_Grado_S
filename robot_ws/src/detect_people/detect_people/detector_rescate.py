#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import time
import numpy as np

# Mensajes compatibles con ROS 2 Jazzy y depthai_ros_driver_v3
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

        # --- SECCIÓN DE CALIBRACIÓN EXPERIMENTAL PARA TESIS ---
        self.distancia_real_referencia = 2.00  # Cambia esto en tus pruebas (1.0, 2.0, 3.0m, etc.)
        self.muestras_Z = []
        self.frecuencia_fps = 0.0
        self.ultimo_tiempo_fps = time.time()
        self.contador_mensajes_ia = 0

        # Suscripciones adaptadas al driver v3
        self.sub_detections = self.create_subscription(
            Detection2DArray,
            '/oak/nn/detections',
            self.detection_callback,
            10)
            
        self.sub_depth = self.create_subscription(
            Image,
            '/oak/stereo/image_raw',
            self.depth_callback,
            10)
            
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)
        
        # VARIABLES DE PERSISTENCIA TEMPORAL (Humo/Oclusión)
        self.ultima_posicion_valida = None
        self.ultimo_tiempo_detectado = time.time()
        self.tiempo_gracia_humo = 1.5  
        
        # LÓGICA DE CONFIRMACIÓN (Mínimo 2 fotogramas seguidos)
        self.contador_detecciones = 0
        self.umbral_confirmacion = 2  
        
        # En Jazzy cambiamos a usar el reloj del nodo para los Timers
        self.tf_timer = self.create_timer(0.1, self.publicar_tf_persistente)
        
        self.get_logger().info('==================================================')
        self.get_logger().info('===  SISTEMA DE RESCATE JAZZY ACTIVO (DRV v3)  ===')
        self.get_logger().info(f'📍 Calibración para Métricas: Real = {self.distancia_real_referencia} m')
        self.get_logger().info('==================================================')

    def depth_callback(self, msg):
        try:
            # Captura el mapa de profundidad de 16 bits en escala milimétrica
            self.mapa_profundidad = self.bridge.imgmsg_to_cv2(msg, desired_encoding='16UC1')
        except Exception as e:
            self.get_logger().error(f'Error lectura profundidad: {str(e)}')

    def detection_callback(self, msg):
        self.contador_mensajes_ia += 1
        ahora_actual = time.time()

        # Calcular frecuencia de inferencia de la IA en la Pi 5
        if self.contador_mensajes_ia % 30 == 0:
            self.frecuencia_fps = 30 / (ahora_actual - self.ultimo_tiempo_fps)
            self.ultimo_tiempo_fps = ahora_actual

        if self.mapa_profundidad is None or not msg.detections:
            if self.contador_detecciones > 0:
                self.contador_detecciones -= 1
            return

        for detection in msg.detections:
            for result in detection.results:
                clase_id = "desconocido"
                if hasattr(result, 'hypothesis'):
                    clase_id = getattr(result.hypothesis, 'class_id', getattr(result.hypothesis, 'id', 'obj'))
                elif hasattr(result, 'id'):
                    clase_id = result.id

                # Validar múltiples nomenclaturas de IDs de personas en YOLO
                if clase_id not in ['person', '15', 15, '0', 0]:
                    continue  

                # Extraer centro de la caja delimitadora
                pixel_x = int(detection.bbox.center.position.x)
                pixel_y = int(detection.bbox.center.position.y)

                alto, ancho = self.mapa_profundidad.shape
                if 0 <= pixel_x < ancho and 0 <= pixel_y < alto:
                    
                    # Tu ventana matemática de vecindad de 15x15 píxeles para promediar
                    rango = 7
                    ventana = self.mapa_profundidad[max(0, pixel_y-rango):min(alto, pixel_y+rango+1), 
                                                max(0, pixel_x-rango):min(ancho, pixel_x+rango+1)]
                    valores_validos = ventana[ventana > 0]
                    
                    if valores_validos.size > 0:
                        distancia_mm = np.median(valores_validos)
                    else:
                        continue 

                    z_metros = distancia_mm / 1000.0

                    # Proyección 3D usando la óptica angular intrínseca de tu OAK-D
                    fov_h_rad = np.radians(69.0)
                    fov_v_rad = np.radians(54.0)
                    x_metros = (pixel_x - (ancho / 2.0)) * (2.0 * z_metros * np.tan(fov_h_rad / 2.0)) / ancho
                    y_metros = (pixel_y - (alto / 2.0)) * (2.0 * z_metros * np.tan(fov_v_rad / 2.0)) / alto

                    # Rango de seguridad de búsqueda y rescate
                    if 0.4 < z_metros < 4.20:
                        self.contador_detecciones += 1
                        
                        if self.contador_detecciones >= self.umbral_confirmacion:
                            self.ultima_posicion_valida = (x_metros, y_metros, z_metros)
                            self.ultimo_tiempo_detectado = time.time()
                            self.contador_detecciones = self.umbral_confirmacion
                            
                            self.muestras_Z.append(z_metros)

                            # --- CÁLCULO ESTADÍSTICO DE MÉTRICAS PARA TU CAPÍTULO DE RESULTADOS ---
                            error_absoluto = abs(self.distancia_real_referencia - z_metros)
                            error_relativo = (error_absoluto / self.distancia_real_referencia) * 100
                            desviacion_estandar = np.std(self.muestras_Z) if len(self.muestras_Z) > 1 else 0.0

                            # --- SALIDA ELEGANTE POR CONSOLA ---
                            print("\n" + "🔥 " * 15)
                            print(f"🚨 [VÍCTIMA CONFIRMADA] Confianza Detector: {result.hypothesis.score*100:.1f}%")
                            print(f"📊 Frecuencia del Sistema : {self.frecuencia_fps:.2f} Hz")
                            print(f"📍 Posición XYZ Calculada : X={x_metros:.2f}m | Y={y_metros:.2f}m | Z={z_metros:.3f}m")
                            print(f"📐 Error Absoluto Obtenido: {error_absoluto:.3f} metros")
                            print(f"📈 Error Relativo Estimado: {error_relativo:.2f} %")
                            print(f"📉 Estabilidad Filtro(std): {desviacion_estandar:.4f} m")
                            print("🔥 " * 15)

    def publicar_tf_persistente(self):
        if self.ultima_posicion_valida is None:
            return
            
        tiempo_transcurrido = time.time() - self.ultimo_tiempo_detectado
        
        # Conservar el marco de coordenadas (TF) si la víctima desaparece momentáneamente en el humo
        if tiempo_transcurrido <= self.tiempo_gracia_humo:
            x, y, z = self.ultima_posicion_valida
            
            t = TransformStamped()
            # Sincronización del timestamp nativa de ROS 2 Jazzy
            t.header.stamp = self.get_clock().now().to_msg()
            t.header.frame_id = 'oak_rgb_camera_optical_frame'
            t.child_frame_id = 'victima_rescate'
            
            t.transform.translation.x = x
            t.transform.translation.y = y
            t.transform.translation.z = z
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