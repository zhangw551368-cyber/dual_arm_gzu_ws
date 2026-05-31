# import cv2
# from cv2 import aruco

# img = cv2.imread("/home/gzu/gzu_ws/src/aruco_ros/test.png")
# gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# d = aruco.getPredefinedDictionary(aruco.DICT_ARUCO_ORIGINAL)
# corners, ids, _ = aruco.detectMarkers(gray, d)
# print("IDs:", ids)
# if ids is not None:
#     aruco.drawDetectedMarkers(img, corners, ids)
#     cv2.imshow("det", img); cv2.waitKey(0)
import cv2
img = cv2.imread("/home/gzu/gzu_ws/src/aruco_ros/test.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
binImg = cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV,11,2)
arucoDict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_6X6_250)
corners, ids, _ = cv2.aruco.detectMarkers(binImg, arucoDict)
print("ids:", ids)
