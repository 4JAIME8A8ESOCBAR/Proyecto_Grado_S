import depthai as dh

devices = dh.Device.getAllAvailableDevices()
print(f"Dispositivos OAK detectados: {len(devices)}")
for dev in devices:
    print(f" - MXID: {dev.getMxId()}, Estado: {dev.state.name}")
