# Simple test to see if Octave works
import subprocess
def test_octave():
    octave_path = r"C:\Program Files\GNU Octave\Octave-10.2.0\mingw64\bin\octave.exe"

    # Test basic octave command
    test_command = [octave_path, '--eval', 'disp("Hello from Octave")']

    try:
        result = subprocess.run(test_command, capture_output=True, text=True, timeout=10)
        print("Test Output:", result.stdout)
        print("Test Errors:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"Test failed: {e}")
        return False


# Call this first
if test_octave():
    print("Octave is working!")
else:
    print("Octave test failed!")
