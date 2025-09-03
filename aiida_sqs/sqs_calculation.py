import json
import os
from aiida import orm
from aiida.engine import CalcJob
from aiida.common.datastructures import CalcInfo, CodeInfo
from aiida.common.folders import Folder

class SQSCalculation(CalcJob):

    _plugin_type_string = "sqs.calculation"
    _SCRIPT_NAME = "run_sqs.py"
    _CORE_NAME = "sqs.py"
    _INPUT_JSON = "input.json"
    _OUTPUT_JSON = "output.json"
    
    @classmethod
    def define(cls, spec):
        super().define(spec)
        spec.input("structure", valid_type=orm.StructureData, help="Input structure")
        spec.input("sub_from", valid_type=orm.Str, help="Substrate from")
        spec.input("sub_to", valid_type=orm.Str, help="Substrate to")
        spec.input("concentrations", valid_type=orm.List, default=lambda: orm.List(list=[0.25, 0.5, 0.75]), help="Concentrations")
        spec.input(
            'max_size',
            valid_type=orm.Int,
            help='The maximum number of atoms in the SQS supercell.',
            default=lambda: orm.Int(16)
        )
        spec.input(
            'max_steps',
            valid_type=orm.Int,
            help='The number of Monte Carlo steps to run the SQS search.',
            default=lambda: orm.Int(10000)
        )
        spec.input(
            'symprec',
            valid_type=orm.Float,
            help='Symmetry precision for `icet`.',
            default=lambda: orm.Float(1e-5)
        )
        spec.input(
            'custom_cutoffs',
            valid_type=orm.List,
            required=False,
            help='Custom cutoff distances for cluster space (optional).',
            default=None
        )
        spec.input(
            'metadata.options.output_filename',
            valid_type=str,
            default='sqs.out'
        )
        spec.output_namespace(
            'sqs_structures',
            valid_type=orm.StructureData,
            help='The generated SQS structures.',
            dynamic=True
        )
        spec.output(
            'misc',
            valid_type=orm.Dict,
            help='A dictionary containing information about the run, '
                 'including formula and any errors.'
        )
        spec.default_output_node = 'misc'

        # Exit codes
        spec.exit_code(300, 'ERROR_NO_OUTPUT_FILE', message='The output file was not found.')
        spec.exit_code(301, 'ERROR_NO_SQS_STRUCTURES_FOUND', message='No SQS structures were generated.')
        spec.exit_code(302, 'ERROR_SQS_GENERATION_FAILED', message='SQS generation failed due to an error.')

    def prepare_for_submission(self, folder: Folder) -> CalcInfo:
        # Collect all inputs to be serialized
        inputs_dict = {
            'structure': self.inputs.structure.get_pymatgen_structure().as_dict(),
            'sub_from': self.inputs.sub_from.value,
            'sub_to': self.inputs.sub_to.value,
            'concentrations': self.inputs.concentrations.get_list(),
            'max_size': self.inputs.max_size.value,
            'max_steps': self.inputs.max_steps.value,
            'symprec': self.inputs.symprec.value,
            'custom_cutoffs': self.inputs.custom_cutoffs.get_list() if self.inputs.custom_cutoffs else None,
        }

        # Write the inputs to a JSON file
        with folder.open(self._INPUT_JSON, 'w') as f:
            json.dump(inputs_dict, f)
        
        # Copy the external run_sqs.py and sqs.pyfile to the working directory
        script_path = os.path.join(os.path.dirname(__file__), self._SCRIPT_NAME)
        with open(script_path, 'r') as f:
            script_content = f.read()
        with folder.open(self._SCRIPT_NAME, 'w') as f:
            f.write(script_content)
            
        sqs_script_path = os.path.join(os.path.dirname(__file__), self._CORE_NAME)
        with open(sqs_script_path, 'r') as f:
            sqs_content = f.read()
        with folder.open('sqs.py', 'w') as f:
            f.write(sqs_content)

        # Create the CalcInfo object
        codeinfo = CodeInfo()
        codeinfo.code_uuid = self.inputs.code.uuid
        codeinfo.cmdline_params = [self._SCRIPT_NAME]
        codeinfo.stdout_name = self.metadata.options.output_filename
        codeinfo.stderr_name = self.metadata.options.output_filename

        calcinfo = CalcInfo()
        calcinfo.uuid = self.uuid
        calcinfo.local_copy_list = []
        calcinfo.remote_copy_list = []
        calcinfo.retrieve_list = [self._OUTPUT_JSON]
        calcinfo.retrieve_temporary_list = []
        calcinfo.codes_info = [codeinfo]
        return calcinfo
