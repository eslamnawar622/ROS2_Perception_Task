import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class CameraNode(Node):
    def __init__(self):
        super().__init__('camera_node')
        # إنشاء الناشر على توبيك /camera_frames
        self.publisher_ = self.create_publisher(Image, '/camera_frames', 10)
        
        # فتح الكاميرا (0 هو رقم الكاميرا الافتراضية)
        self.cap = cv2.VideoCapture(0) 
        self.bridge = CvBridge()
        
        # إعداد التايمر ليعمل كل 0.05 ثانية (يعادل 20 إطار في الثانية)
        self.timer = self.create_timer(0.05, self.timer_callback)

    def timer_callback(self):
        ret, frame = self.cap.read()
        if ret:
            # تحويل صورة OpenCV إلى رسالة ROS Image
            img_msg = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
            self.publisher_.publish(img_msg)
            self.get_logger().info('Streaming camera frames...')
        else:
            self.get_logger().error('Failed to capture frame from camera')

def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # إغلاق الكاميرا عند إيقاف البرنامج
        node.cap.release()
        node.destroy_node()
        rclpy.shutdown()
