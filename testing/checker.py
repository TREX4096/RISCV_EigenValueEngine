import numpy as np
import subprocess
import re
import os
import time

# --- CONFIGURATION ---

# 1. SET THIS PATH:
# Update this to the full path of your rars.jar file.
# Use double backslashes "\\" for Windows paths.
RARS_PATH = r"rars1_6.jar" # <-- UPDATE THIS

# 2. SET THIS PATH:
# This is the path to your RISC-V assembly file.
ASM_FILE_PATH = r"testing\test.S"

# 3. SET THIS:
# How long to wait for RARS to finish (in seconds)
TIMEOUT_SECONDS = 10

# --- END CONFIGURATION ---


# Test cases are now stored directly as a Python list.
# This is cleaner and more reliable than parsing a big string.
TEST_CASES = [
    # Test 1
    {
        "n": 6,
        "a": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0,
              2.0, 1.0, 2.0, 1.0, 2.0, 1.0,
              3.0, 0.0, 1.0, 2.0, 1.0, 0.0,
              1.0, 2.0, 3.0, 4.0, 3.0, 2.0,
              2.0, 1.0, 0.0, 1.0, 2.0, 1.0,
              1.0, 3.0, 2.0, 4.0, 1.0, 5.0],
        "x": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    },
    # Test 2
    {
        "n": 6,
        "a": [1.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 1.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 1.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 1.0],
        "x": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    },
    # Test 3
    {
        "n": 6,
        "a": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        "x": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    },
    # Test 4
    {
        "n": 6,
        "a": [2.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 1.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 3.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 2.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 4.0],
        "x": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    },
    # Test 5
    {
        "n": 6,
        "a": [1.0, 2.0, 3.0, 1.0, 1.0, 1.0,
              0.0, 2.0, 1.0, 2.0, 1.0, 1.0,
              0.0, 0.0, 1.0, 1.0, 2.0, 1.0,
              0.0, 0.0, 0.0, 3.0, 1.0, 2.0,
              0.0, 0.0, 0.0, 0.0, 1.0, 4.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 2.0],
        "x": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    },
    # Test 6
    {
        "n": 6,
        "a": [10.0, 0.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 10.0, 0.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 10.0, 0.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 10.0, 0.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 10.0, 0.0,
              0.0, 0.0, 0.0, 0.0, 0.0, 10.0],
        "x": [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]
    },
    # Test 7
    {
        "n": 3,
        "a": [1.0, 2.0, 3.0,
              4.0, 5.0, 6.0,
              7.0, 8.0, 9.0],
        "x": [1.0, 2.0, 3.0]
    },
    # Test 8
    {
        "n": 3,
        "a": [1.0, 2.0, 3.0,
              0.0, 1.0, 4.0,
              5.0, 6.0, 0.0],
        "x": [1.0, 1.0, 1.0]
    },
    # Test 9
    {
        "n": 4,
        "a": [1.0, 1.0, 2.0, 1.0,
              2.0, 1.0, 1.0, 1.0,
              1.0, 2.0, 1.0, 1.0,
              1.0, 1.0, 1.0, 2.0],
        "x": [1.0, 0.0, 0.0, 1.0]
    },
    # Test 10
    {
        "n": 4,
        "a": [2.0, 0.0, 0.0, 0.0,
              0.0, 3.0, 0.0, 0.0,
              0.0, 0.0, 4.0, 0.0,
              0.0, 0.0, 0.0, 5.0],
        "x": [1.0, 2.0, 3.0, 4.0]
    }
]


def calculate_golden(n, a_list, x_list):
# This function is unchanged
    """Calculates the correct answers using numpy."""
    a = np.array(a_list, dtype=np.float32).reshape((n, n))
    x = np.array(x_list, dtype=np.float32)
    
    y = a @ x
    det_a = np.linalg.det(a)
    sum_y = np.sum(y)
    
    # Your flag logic is det > sum
    flag = 1 if det_a > sum_y else 0
    
    return {
        "y": y,
        "det_a": det_a,
        "sum_y": sum_y,
        "flag": flag
    }

def generate_asm_file(test_case, base_asm_text, output_path="temp_test.asm"):
# This function is unchanged
    """Creates a new .asm file for a specific test case."""
    
    n = test_case['n']
    a_str = ", ".join(map(str, test_case['a']))
    x_str = ", ".join(map(str, test_case['x']))
    
    # Calculate space needed
    y_space = n * 4
    b_space = n * n * 4
    t_space = n * n * 4
    
    # This is the .data section from your RISC-V code, turned into a template.
    data_section = f"""
.data
N:  .word   {n}
A:  .float  {a_str}
X:  .float  {x_str}
Y:  .space  {y_space}
B:  .space  {b_space}
T:  .space  {t_space}

det_faddeev:.float  0.0
    f_zero:     .float 0.0
    f_one:      .float 1.0
    f_not_one:  .float -1.0
    
    det_result:
        .float 0.0
    
    comparison_flag:
        .word 0
    sigma_y:
        .float 0.0
    
    str_det_gaussian:
        .string "\\nFinal Determinant by gaussain elimnation: "
    str_det_faddeev:
        .string "\\nFinal Determinant by Faddeev-Leverrier Method: "
    str_sigma:
        .string "\\nFinal Sum of Y: "
    str_flag:
        .string "\\nComparison Flag (det > sum): "
"""
    
    # Combine the new data section with the existing text section
    full_asm_code = data_section + base_asm_text
    
    with open(output_path, "w", encoding='utf-8') as f:
        f.write(full_asm_code)
    
    return os.path.abspath(output_path)

def run_rars(asm_file_path):
# This function is unchanged
    """Runs the .asm file with RARS and captures the output."""
    if not os.path.exists(RARS_PATH):
        return {
            "error": f"RARS not found at: {RARS_PATH}\nPlease update RARS_PATH variable."
        }
        
    command = ['java', '-jar', RARS_PATH, asm_file_path]
    
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            encoding='utf-8'
        )
        return {"stdout": result.stdout, "stderr": result.stderr}
    
    except subprocess.TimeoutExpired:
        return {"error": "RARS execution timed out."}
    except Exception as e:
        return {"error": f"An error occurred while running RARS: {e}"}

def parse_rars_output(output):
# This function is unchanged
    """Parses the RARS console output to extract calculated values."""
    try:
        gauss_det = float(re.search(r"Final Determinant by gaussain elimnation:\s*(-?[\d\.]+)", output).group(1))
        faddeev_det = float(re.search(r"Final Determinant by Faddeev-Leverrier Method:\s*(-?[\d\.]+)", output).group(1))
        sum_y = float(re.search(r"Final Sum of Y:\s*(-?[\d\.]+)", output).group(1))
        flag = int(re.search(r"Comparison Flag \(det > sum\):\s*(\d+)", output).group(1))
        
        return {
            "gauss_det": gauss_det,
            "faddeev_det": faddeev_det,
            "sum_y": sum_y,
            "flag": flag
        }
    except Exception as e:
        return {"parse_error": f"Could not parse RARS output. Error: {e}\nOutput was:\n{output}"}

def main():
# This function is mostly unchanged
    print("--- RISC-V Automated Test Harness ---")
    
    # --- ADDED: Color and icon codes ---
    GREEN = '\033[92m'
    RED = '\033[91m'
    RESET = '\033[0m'
    TICK = f"{GREEN}\u2705{RESET}"  # Green check
    CROSS = f"{RED}\u274C{RESET}" # Red X
    # ---
    
    if not os.path.exists(RARS_PATH):
        print(f"\n[ERROR] RARS not found at '{RARS_PATH}'")
        print("Please edit 'test_harness.py' and set the RARS_PATH variable correctly.")
        return

    if not os.path.exists(ASM_FILE_PATH):
        print(f"\n[ERROR] Assembly file not found at '{ASM_FILE_PATH}'")
        print("Please edit 'test_harness.py' and set the ASM_FILE_PATH variable correctly.")
        return

    # Read the .text section from your .asm file
    try:
        with open(ASM_FILE_PATH, 'r', encoding='utf-8') as f:
            full_asm_content = f.read()
        
        # Find the .text section
        text_section_match = re.search(r'\.text', full_asm_content)
        if not text_section_match:
            print(f"[ERROR] No '.text' section found in {ASM_FILE_PATH}")
            return
        
        # Get everything from .text onwards
        asm_text_section = full_asm_content[text_section_match.start():]
    except Exception as e:
        print(f"[ERROR] Could not read assembly file: {e}")
        return

    
    # 1. Use the pre-defined TEST_CASES list
    #    No parsing needed!
    test_cases = TEST_CASES
    print(f"Found {len(test_cases)} test cases to run.\n")
    
    if not test_cases:
        # This should not happen now
        print("[ERROR] No test cases were found. Check the TEST_CASES list.")
        return

    total_passed = 0
    
    for i, test in enumerate(test_cases):
    # The rest of the main() function is unchanged
        print(f"--- Test Case {i+1} (N={test['n']}) ---")
        
        # 2. Calculate golden values
        golden = calculate_golden(test['n'], test['a'], test['x'])
        
        # 3. Generate the temporary .asm file
        temp_asm_path = generate_asm_file(test, asm_text_section)
        
        # 4. Run RARS
        start_time = time.time()
        rars_result = run_rars(temp_asm_path)
        end_time = time.time()
        
        print(f"  RARS execution time: {end_time - start_time:.2f}s")
        
        # 5. Check for RARS errors
        if "error" in rars_result:
            print(f"  [FAIL] RARS execution failed: {rars_result['error']}")
            continue
            
        if rars_result["stderr"]:
            print(f"  [RARS WARNING]\n{rars_result['stderr']}")
            
        # 6. Parse the RARS output
        rars_output = rars_result["stdout"]
        parsed = parse_rars_output(rars_output)
        
        if "parse_error" in parsed:
            print(f"  [FAIL] Could not parse RARS output: {parsed['parse_error']}")
            continue
            
        # 7. Compare and report (REVISED)
        passed = True
        print("  Results:")
        print("Expected det from numpy:", golden['det_a'])
        # Compare Gaussian Determinant
        print(f"  Gaussian Det:   Expected {golden['det_a']:<12.6f}, Got {parsed['gauss_det']}", end="")
        if np.isclose(golden['det_a'], parsed['gauss_det'], atol=1e-3):
            print(f" {TICK}")
        else:
            passed = False
            print(f" {CROSS}")
            
        # Compare Faddeev Determinant
        print(f"  Faddeev Det:    Expected {golden['det_a']:<12.6f}, Got {parsed['faddeev_det']}", end="")
        if np.isclose(golden['det_a'], parsed['faddeev_det'], atol=1e-3):
            print(f" {TICK}")
        else:
            passed = False
            print(f" {CROSS}")
        
        # Compare Sum(Y)
        print(f"  Sum(Y):         Expected {golden['sum_y']:<12.6f}, Got {parsed['sum_y']}", end="")
        if np.isclose(golden['sum_y'], parsed['sum_y'], atol=1e-3):
            print(f" {TICK}")
        else:
            passed = False
            print(f" {CROSS}")
        
        # Compare Flag
        print(f"  Comparison Flag: Expected {golden['flag']:<12}, Got {parsed['flag']}", end="")
        if golden['flag'] == parsed['flag']:
            print(f" {TICK}")
        else:
            passed = False
            print(f" {CROSS}")
            
        if passed:
            total_passed += 1
            print(f"  Overall: {GREEN}[PASS]{RESET}")
        else:
            print(f"  Overall: {RED}[FAIL]{RESET}")
        print("-" * 25)

    print(f"\n--- Test Summary ---")
    print(f"Passed: {total_passed} / {len(test_cases)}")
    
    # Clean up the temporary file
    if os.path.exists("temp_test.asm"):
        os.remove("temp_test.asm")

if __name__ == "__main__":
    main()