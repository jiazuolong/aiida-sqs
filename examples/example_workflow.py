from aiida.engine import run
from aiida.orm import StructureData, Str, List
from aiida_sqs.sqs_calculation import SQSCalculation
from pathlib import Path
from aiida import engine, orm
from aiida.orm import StructureData
from pymatgen.core import Structure, Lattice

# 创建示例结构
lattice = Lattice.cubic(4.0)
structure_pmg = Structure(lattice, ["Al", "Al"], [[0, 0, 0], [0.5, 0.5, 0.5]])
structure = StructureData(pymatgen=structure_pmg)

sub_from = Str('Al')
sub_to = Str('Pd')
concentrations = List(list=[0.25, 0.5, 0.75])
custom_cutoffs = List(list=[6.0, 4.0])  

inputs = {
    'structure': structure,
    'sub_from': sub_from,
    'sub_to': sub_to,
    'concentrations': concentrations,
    'custom_cutoffs': custom_cutoffs,
    'code': load_code('vasp-6.3.2@sugon-xh-v2'),  
    'metadata': {
        'options': {
            'queue_name' : 'xhhctdnormal',
            'resources': {'num_machines': 1},
            'max_wallclock_seconds': 3600,
        }
    }
}

result = run(SQSCalculation, **inputs)
