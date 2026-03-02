import os
import ctypes

def get_free_space_mb(dirname):
    """Return folder/drive free space (in megabytes)."""
    free_bytes = ctypes.c_ulonglong(0)
    ctypes.windll.kernel32.GetDiskFreeSpaceExW(ctypes.c_wchar_p(dirname), None, None, ctypes.pointer(free_bytes))
    return free_bytes.value / 1024 / 1024

def execute(context=None):
    """
    Provides a basic summary of system stats using built-in Windows APIs.
    We avoid psutil here to not introduce heavy external dependencies, relying on standard ctypes for simple info.
    """
    # Note: For Deep CPU/RAM stats without psutil, we will fetch standard environment info.
    try:
        import platform
        
        os_info = platform.system() + " " + platform.release()
        cores = os.cpu_count()
        
        # Windows API to get RAM
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
            
        memory_status = MEMORYSTATUSEX()
        memory_status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory_status))
        
        total_ram = memory_status.ullTotalPhys / (1024**3)
        avail_ram = memory_status.ullAvailPhys / (1024**3)
        load = memory_status.dwMemoryLoad
        
        space_c = get_free_space_mb("C:\\") / 1024
        
        report = (
            f"System Status Report:\n"
            f"- OS: {os_info}\n"
            f"- CPU Cores: {cores}\n"
            f"- RAM Load: {load}% ({avail_ram:.1f} GB free of {total_ram:.1f} GB total)\n"
            f"- C: Drive Space: {space_c:.1f} GB free"
        )
        return report

    except Exception as e:
        return f"Failed to retrieve system stats: {e}"
