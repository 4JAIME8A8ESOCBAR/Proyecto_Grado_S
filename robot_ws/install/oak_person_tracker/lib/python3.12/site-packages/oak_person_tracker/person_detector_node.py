#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
import depthai as dh
import cv2
from vision_msgs.msg import Detection3DArray, Detection3D, ObjectHypothesisWithPose
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Pose

class SpatialPersonDetector(Node):
    def __init__(self):
        super().__init__('spatial_person_detector')

        # Publicadores de ROS 2
        self.detection_pub = self.create_publisher(Detection3DArray, '/detected_persons_3d', 10)
        self.marker_pub = self.create_publisher(MarkerArray, '/detected_persons_markers', 10)

        self.get_logger().info('Inicializando pipeline de DepthAI para detección espacial de personas...')
        
        # 1. Crear el Pipeline de DepthAI
        self.pipeline = dh.Pipeline()

        # Nodos del Pipeline de la OAK-D
        cam_rgb = self.pipeline.create(dh.node.ColorCamera)
        spatial_nn = self.pipeline.create(dh.node.MobileNetSpatialDetectionNetwork)
        mono_left = self.pipeline.create(dh.node.MonoCamera)
        mono_right = self.pipeline.create(dh.node.MonoCamera)
        stereo = self.pipeline.create(dh.node.StereoDepth)
        xout_nn = self.pipeline.create(dh.node.XLinkOut)

        xout_nn.setStreamName("detections")

        # Configuración de la Cámara Color (RGB)
        cam_rgb.setPreviewSize(300, 300)
        cam_rgb.setResolution(dh.ColorCameraProperties.SensorResolution.THE_1080_P)
        cam_rgb.setInterleaved(False)
        cam_rgb.setColorOrder(dh.ColorCameraProperties.ColorOrder.BGR)

        # Configuración de las Cámaras Monocromáticas (Estéreo)
        mono_left.setResolution(dh.MonoCameraProperties.SensorResolution.THE_400_P)
        mono_left.setBoardSocket(dh.CameraBoardSocket.LEFT)
        mono_right.setResolution(dh.MonoCameraProperties.SensorResolution.THE_400_P)
        mono_right.setBoardSocket(dh.CameraBoardSocket.RIGHT)

        # Configuración de la profundidad Estéreo
        stereo.setDefaultProfilePreset(dh.StereoDepthProperties.PresetMode.HIGH_DENSITY)
        stereo.setDepthAlign(dh.CameraBoardSocket.RGB)

        # Configuración de la Red Neuronal Espacial
        # Usamos el modelo preentrenado mobilenet-ssd (detecta la clase 15: person)
        spatial_nn.setBlobPath(dh.blobconverter.from_zoo(name="mobilenet-ssd", shaves=6))
        spatial_nn.setConfidenceThreshold(0.5)
        spatial_nn.input.setBlocking(False)

        # Parámetros espaciales
        spatial_nn.setBoundingBoxScaleFactor(0.5)
        spatial_nn.setDepthLowerThreshold(100)   # 10 cm mínimo
        spatial_nn.setDepthUpperThreshold(10000) # 10 m máximo

        # Enlaces de conexión entre nodos dentro de la VPU de la OAK-D
        mono_left.out.link(stereo.left)
        mono_right.out.link(stereo.right)
        cam_rgb.preview.link(spatial_nn.input)
        stereo.depth.link(spatial_nn.inputDepth)
        spatial_nn.out.link(xout_nn.input)

        # Conectar con el dispositivo OAK-D
        self.device = dh.Device(self.pipeline)
        self.detection_queue = self.device.getOutputQueue(name="detections", maxSize=4, blocking=False)

        # Timer para consultar la cola de la VPU a 30 Hz
        self.timer = self.create_timer(0.033, self.timer_callback)
        self.get_logger().info('¡Nodo de Detección Espacial activo y listo!')

    def timer_callback(self):
        in_det = self.detection_queue.get() if self.detection_queue.has() else None

        if in_det is not None:
            detections = in_det.detections

            det_array_msg = Detection3DArray()
            det_array_msg.header.stamp = self.get_clock().now().to_msg()
            det_array_msg.header.frame_id = 'oak_frame'

            marker_array = MarkerArray()
            marker_id = 0

            for det in detections:
                # La clase 15 en mobilenet-ssd corresponde a 'person'
                if det.label == 15:
                    # Las coordenadas de DepthAI vienen en mm; convertimos a metros para ROS 2
                    x_m = det.spatialCoordinates.x / 1000.0
                    y_m = det.spatialCoordinates.y / 1000.0
                    z_m = det.spatialCoordinates.z / 1000.0

                    self.get_logger().info(
                        f"Persona detectada -> X: {x_m:.2f}m, Y: {y_m:.2f}m, Z (Distancia): {z_m:.2f}m"
                    )

                    # Crear mensaje Detection3D
                    detection3d = Detection3D()
                    detection3d.header = det_array_msg.header
                    
                    hypothesis = ObjectHypothesisWithPose()
                    hypothesis.hypothesis.class_id = "person"
                    hypothesis.hypothesis.score = det.confidence
                    
                    detection3d.results.append(hypothesis)
                    detection3d.bbox.center.position.x = x_m
                    detection3d.bbox.center.position.y = y_m
                    detection3d.bbox.center.position.z = z_m

                    det_array_msg.detections.append(detection3d)

                    # Crear marcador visual (esfera roja) para RViz2
                    marker = Marker()
                    marker.header = det_array_msg.header
                    marker.ns = "persons"
                    marker.id = marker_id
                    marker.type = Marker.SPHERE
                    marker.action = Marker.ADD
                    marker.pose.position.x = x_m
                    marker.pose.position.y = y_m
                    marker.pose.position.z = z_m
                    marker.scale.x = 0.3
                    marker.scale.y = 0.3
                    marker.scale.z = 0.3
                    marker.color.a = 0.8
                    marker.color.r = 1.0
                    marker.color.g = 0.0
                    marker.color.b = 0.0

                    marker_array.markers.append(marker)
                    marker_id += 1

            # Publicar mensajes
            if len(det_array_msg.detections) > 0:
                self.detection_pub.publish(det_array_msg)
                self.marker_pub.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    node = SpatialPersonDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
