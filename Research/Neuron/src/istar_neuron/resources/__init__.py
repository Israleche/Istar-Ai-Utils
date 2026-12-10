"""Resource estimation and hardware profiles.

Import submodules directly, e.g. ``istar_neuron.resources.estimator``.  This
package deliberately re-exports nothing: eager re-exports make ``python -m
istar_neuron.resources.estimator`` emit a RuntimeWarning because the module is
imported before runpy executes it.
"""
