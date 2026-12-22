import numpy as np
def remap(f):
 return float(np.interp(f,[517.,527.5,528.,529.,530.,532.,533.5],[517.,523.6,524.8,527.9,531.,531.95,533.5])) if 517.<f<533.5 else f
