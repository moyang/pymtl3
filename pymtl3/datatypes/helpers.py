"""
========================================================================
helpers.py
========================================================================
Useful helper functions of Bits operations. Ideally these functions
should be implemented in RPython.

Author : Shunning Jiang
Date   : Nov 3, 2017
"""
import math
import os

from .bits_import import *

def clog2( N ):
  assert N > 0  
  return (N - 1).bit_length()

if os.getenv("PYMTL_CPP_BITS") == "1":
  from ._cpp_ext import load_cpp_ext as _load_cpp_ext
  _cpp_ext = _load_cpp_ext()
  concat     = _cpp_ext.concat
  reduce_and = _cpp_ext.reduce_and
  reduce_or  = _cpp_ext.reduce_or
  reduce_xor = _cpp_ext.reduce_xor
  sext       = _cpp_ext.sext
  trunc      = _cpp_ext.trunc
  zext       = _cpp_ext.zext
else:
  try:
    from mamba import concat
  except:
    def concat( *args ):
      value = nbits = 0

      for x in args:
        xnb = x.nbits
        nbits += xnb
        value = (value << xnb) | x.uint()

      return Bits( nbits, value )

  def trunc( value, new_width ):
    if isinstance( new_width, int ):
      assert new_width <= value.nbits
      return Bits( new_width, value.uint(), trunc_int=True )
    else:
      assert issubclass( new_width, Bits )
      return new_width( value.uint(), trunc_int=True )

  def zext( value, new_width ):
    if isinstance( new_width, int ):
      assert new_width >= value.nbits
      return Bits( new_width, value.uint() )
    else:
      assert issubclass( new_width, Bits )
      return new_width( value.uint() )

  def sext( value, new_width ):
    if isinstance( new_width, int ):
      assert new_width >= value.nbits
      return Bits( new_width, value.int() )
    else:
      assert issubclass( new_width, Bits )
      return new_width( value.int() )

  def reduce_and( value ):
    try:
      return b1( int(value) == (1 << value.nbits) - 1 )
    except AttributeError:
      raise TypeError("Cannot call reduce_and on int")

  def reduce_or( value ):
    try:
      return b1( int(value) != 0 )
    except AttributeError:
      raise TypeError("Cannot call reduce_or on int")

  def reduce_xor( value ):
    try:
      pop_count = 0
      value = int(value)
      while value != 0:
        pop_count += value & 1
        value >>= 1
      return b1( pop_count & 1 )

    except AttributeError:
      raise TypeError("Cannot call reduce_xor on int")
