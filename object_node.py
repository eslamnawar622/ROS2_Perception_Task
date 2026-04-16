import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO

class ObjectDetectionNode(Node):
    def __init__(self):
        super().__init__('object_node')
        
        # الاشتراك في الكاميرا (نود الطالب رقم 1)
        self.subscription = self.create_subscription(
            Image, '/camera_frames', self.listener_callback, 10)
            
        # الناشر الخاص بالأجسام (إلى نود السلوك - نود الطالب رقم 2)
        self.obj_pub = self.create_publisher(String, '/object_data', 10)
        
        self.bridge = CvBridge()
        
        # تحميل موديل YOLOv8 Nano (خفيف ومناسب للـ RTX 3050)
        self.get_logger().info('Loading YOLOv8 model...')
        self.model = YOLO('yolov8n.pt') 
        
        # القائمة السوداء للأدوات المحظورة
        self.forbidden_objects = ['cell phone', 'book', 'laptop', 'remote']
        
        self.get_logger().info('Object Detection Node (Student 3) Started Successfully')

    def listener_callback(self, data):
        # 1. تحويل الصورة من ROS لـ OpenCV
        frame = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        
        # 2. تشغيل YOLO (كشف الأجسام)
        results = self.model(frame, verbose=False, stream=False)
        
        detected_item = "None"
        
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = self.model.names[cls_id]
                
                # التحقق من وجود مخالفة
                if label in self.forbidden_objects:
                    detected_item = label
                    # رسم مربع أحمر للتحذير
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                    cv2.putText(frame, f"FORBIDDEN: {label}", (x1, y1-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        # 3. نشر الحالة النهائية
        msg = String()
        msg.data = detected_item
        self.obj_pub.publish(msg)
        
        # عرض المعاينة للتأكد
        cv2.imshow("Student 3 - YOLO Monitor", frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = ObjectDetectionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()
