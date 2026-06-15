import time
import os
import matplotlib.pyplot as plt
import numpy as np

import rc4
import aes_cipher

SIZES = {
    "1 KB": 1024,
    "100 KB": 100 * 1024,
    "1 MB": 1024 * 1024
}

BENCHMARK_KEY = "TestSecretKey2026!"

def create_dummy_file(filename, size_in_bytes):
    with open(filename, 'w', encoding='utf-8') as f:
        f.write('A' * size_in_bytes)

def measure_performance(algorithm_name, encrypt_func, decrypt_func, plaintext, key):
    # Measure Encryption
    start_enc = time.perf_counter()
    ciphertext = encrypt_func(plaintext, key)
    enc_time = time.perf_counter() - start_enc
    
    # Measure Decryption
    start_dec = time.perf_counter()
    decrypted_text = decrypt_func(ciphertext, key)
    dec_time = time.perf_counter() - start_dec

    return enc_time, dec_time

# MAIN EXECUTION SCRIPT
if __name__ == "__main__":
    print("\n==============================================")
    print("      CRYPTOGRAPHY PERFORMANCE BENCHMARK        ")
    print("==============================================\n")
    
    for size_name, size_bytes in SIZES.items():
        filename = f"testfile_{size_name.replace(' ', '')}.txt"
        create_dummy_file(filename, size_bytes)
        
    print("\n--- Running Benchmarks (Please wait...) ---\n")
    
    print(f"{'Algorithm':<10} | {'File Size':<10} | {'Encryption Time (s)':<20} | {'Decryption Time (s)':<20}")
    print("-" * 70)
    
    # Lists to store data for the graph
    file_labels = list(SIZES.keys())
    rc4_enc_times, rc4_dec_times = [], []
    aes_enc_times, aes_dec_times = [], []
    
    for size_name, size_bytes in SIZES.items():
        filename = f"testfile_{size_name.replace(' ', '')}.txt"
        with open(filename, 'r', encoding='utf-8') as f:
            plaintext = f.read()
        
        # Test RC4
        rc4_enc, rc4_dec = measure_performance("RC4", rc4.encrypt_message, rc4.decrypt_message, plaintext, BENCHMARK_KEY)
        rc4_enc_times.append(rc4_enc)
        rc4_dec_times.append(rc4_dec)
        print(f"{'RC4':<10} | {size_name:<10} | {rc4_enc:<20.6f} | {rc4_dec:<20.6f}")
        
        # Test AES
        aes_enc, aes_dec = measure_performance("AES", aes_cipher.encrypt_message, aes_cipher.decrypt_message, plaintext, BENCHMARK_KEY)
        aes_enc_times.append(aes_enc)
        aes_dec_times.append(aes_dec)
        print(f"{'AES':<10} | {size_name:<10} | {aes_enc:<20.6f} | {aes_dec:<20.6f}")
        print("-" * 70)
        
    # GRAPH GENERATION
    print("\n[*] Generating graphical comparison...")
    
    x = np.arange(len(file_labels))  # the label locations
    width = 0.35  # the width of the bars

    # Create a figure with two subplots (side by side)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Plot 1: Encryption Times
    ax1.bar(x - width/2, rc4_enc_times, width, label='RC4 (Stream)', color='skyblue')
    ax1.bar(x + width/2, aes_enc_times, width, label='AES (Block)', color='salmon')
    ax1.set_ylabel('Time (Seconds)')
    ax1.set_title('Encryption Performance Comparison')
    ax1.set_xticks(x)
    ax1.set_xticklabels(file_labels)
    ax1.legend()
    ax1.grid(axis='y', linestyle='--', alpha=0.7)

    # Plot 2: Decryption Times
    ax2.bar(x - width/2, rc4_dec_times, width, label='RC4 (Stream)', color='skyblue')
    ax2.bar(x + width/2, aes_dec_times, width, label='AES (Block)', color='salmon')
    ax2.set_ylabel('Time (Seconds)')
    ax2.set_title('Decryption Performance Comparison')
    ax2.set_xticks(x)
    ax2.set_xticklabels(file_labels)
    ax2.legend()
    ax2.grid(axis='y', linestyle='--', alpha=0.7)

    # Finalize and Save the Graph
    plt.tight_layout()
    graph_filename = "performance_comparison_graph.png"
    plt.savefig(graph_filename, dpi=300) # Save as high-quality PNG
    print(f"[+] Graphical comparison saved successfully as: {graph_filename}")
    
    # Automatically open the graph in a window (optional)
    plt.show()