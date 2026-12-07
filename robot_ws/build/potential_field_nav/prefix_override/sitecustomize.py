import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/raspandres/Documents/Proyecto_Grado_/robot_ws/install/potential_field_nav'
