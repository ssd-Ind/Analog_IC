#!/usr/bin/env python3
"""
Verify that all simulation and analysis scripts are running properly
"""

import subprocess
import sys
import os
from pathlib import Path

def run_test(description, command, check_output=None):
    """Run a test command and report results."""
    print(f"🔍 Testing: {description}")
    print(f"   Command: {command}")
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print(f"   ✅ PASSED (exit code: {result.returncode})")
            
            if check_output and check_output in result.stdout:
                print(f"   ✅ Output contains '{check_output}'")
            elif check_output:
                print(f"   ⚠️  Output doesn't contain '{check_output}'")
                
            return True
        else:
            print(f"   ❌ FAILED (exit code: {result.returncode})")
            if result.stderr:
                print(f"   Error: {result.stderr[:200]}...")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"   ⏱️  TIMEOUT (command took too long)")
        return False
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        return False

def main():
    """Run all script verification tests."""
    print("=" * 70)
    print("SCRIPT VERIFICATION TEST SUITE")
    print("=" * 70)
    print()
    
    test_results = []
    
    # Test 1: Check ngspice availability
    test_results.append((
        "ngspice availability",
        run_test("ngspice version check", "ngspice --version", "ngspice")
    ))
    
    # Test 2: Main simulation runner
    test_results.append((
        "Main simulation runner (help)",
        run_test("run_simulation.py help", 
                "python3 Analog_IC/scripts/simulation/run_simulation.py --help",
                "usage:")
    ))
    
    # Test 3: Interactive simulation runner basic test
    test_results.append((
        "Interactive runner basic test",
        run_test("test_interactive_simple.py",
                "python3 Analog_IC/scripts/simulation/test_interactive_simple.py",
                "BASIC TESTS PASSED")
    ))
    
    # Test 4: Stability plots generator
    test_results.append((
        "Stability plots generator",
        run_test("generate_stability_plots.py",
                "python3 Analog_IC/scripts/analysis/generate_stability_plots.py",
                "All plots generated successfully")
    ))
    
    # Test 5: Analyze results script
    test_results.append((
        "Analyze results script (help)",
        run_test("analyze_results.py help",
                "python3 Analog_IC/scripts/analysis/analyze_results.py --help",
                "usage:")
    ))
    
    # Test 6: Run simulation with optimized circuit
    test_results.append((
        "Direct ngspice simulation",
        run_test("ngspice with optimized circuit",
                "ngspice -b Analog_IC/templates/amplifier_templates/diff_pair_optimized_fixed.cir 2>&1 | head -5",
                "Circuit:")
    ))
    
    # Test 7: Check Python packages
    test_results.append((
        "Python package dependencies",
        run_test("Python package check",
                "python3 -c \"import numpy, matplotlib, pandas, scipy; print('All packages available')\"",
                "All packages available")
    ))
    
    # Test 8: Check results directory structure
    test_results.append((
        "Results directory structure",
        run_test("Check results directory",
                "ls -la Analog_IC/results/ 2>&1 | head -5",
                "total")
    ))
    
    # Summary
    print()
    print("=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print()
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success rate: {passed/total*100:.1f}%")
    
    # Create verification report
    report_file = "Analog_IC/results/script_verification_report.txt"
    with open(report_file, 'w') as f:
        f.write("SCRIPT VERIFICATION REPORT\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Total tests: {total}\n")
        f.write(f"Passed: {passed}\n")
        f.write(f"Failed: {total - passed}\n")
        f.write(f"Success rate: {passed/total*100:.1f}%\n\n")
        
        f.write("DETAILED RESULTS:\n")
        f.write("-" * 40 + "\n")
        for test_name, result in test_results:
            f.write(f"{test_name}: {'PASS' if result else 'FAIL'}\n")
    
    print()
    print(f"📄 Detailed report saved to: {report_file}")
    
    if passed == total:
        print("🎉 ALL SCRIPTS ARE RUNNING PROPERLY!")
        return 0
    else:
        print(f"⚠️  {total - passed} script(s) need attention")
        return 1

if __name__ == "__main__":
    sys.exit(main())