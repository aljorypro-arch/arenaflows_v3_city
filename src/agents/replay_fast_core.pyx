
# cython: language_level=3
# distutils: language = c++

"""
⚔️ REPLAY FAST CORE (Cython Edition)
This module provides C-level speed for data processing in the Replay Engine.

How to compile (Royal Decree):
python setup_cython.py build_ext --inplace
"""

import numpy as np
cimport numpy as cnp

# Define a struct for Candle Data for maximum memory efficiency
cdef struct Candle:
    double open
    double high
    double low
    double close
    double volume
    long long timestamp

def process_candles_fast(cnp.ndarray[cnp.float64_t, ndim=2] data_array):
    """
    Processes a 2D NumPy array of OHLCV data at C speed.
    This bypasses the Python interpreter's overhead for each row.
    """
    cdef int n = data_array.shape[0]
    cdef int i
    
    # We use memoryviews for zero-copy access
    cdef double[:, :] mv = data_array
    
    # Pre-allocate result list (or use a C++ vector for even more speed)
    results = []
    
    for i in range(n):
        # In a real Cython implementation, we could do signal detection or 
        # complex math here in pure C.
        # For now, we prepare the data for the Replay Engine.
        row_data = {
            'open': mv[i, 0],
            'high': mv[i, 1],
            'low': mv[i, 2],
            'close': mv[i, 3],
            'volume': mv[i, 4]
        }
        results.append(row_data)
        
    return results

cpdef double calculate_volatility_fast(double[:] prices):
    """Example of a pure C function for high-speed calculation."""
    cdef int n = prices.shape[0]
    cdef int i
    cdef double mean = 0
    cdef double diff_sq_sum = 0
    
    for i in range(n):
        mean += prices[i]
    mean /= n
    
    for i in range(n):
        diff_sq_sum += (prices[i] - mean) ** 2
        
    return (diff_sq_sum / n) ** 0.5
