from pycaw.pycaw import AudioUtilities
devices = AudioUtilities.GetSpeakers()
with open("pycaw_debug.txt", "w") as f:
    f.write("DIR:\n")
    f.write(str(dir(devices)) + "\n")
    f.write("VARS:\n")
    try:
        f.write(str(vars(devices)) + "\n")
    except Exception as e:
        f.write("No vars: " + str(e) + "\n")
