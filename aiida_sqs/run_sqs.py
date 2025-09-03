
import json
from .sqs import generate_sqs_structures

# Read input JSON
with open('input.json', 'r') as f:
    inputs = json.load(f)

# Run SQS generation
try:
    sqs_structures, result = generate_sqs_structures(
        structure_data=inputs['structure'],
        sub_from=inputs['sub_from'],
        sub_to=inputs['sub_to'],
        concentrations=inputs['concentrations'],
        max_size=inputs['max_size'],
        max_steps=inputs['max_steps'],
        symprec=inputs['symprec'],
        custom_cutoffs=inputs.get('custom_cutoffs')  # Use .get() to handle optional parameter
    )

    # Prepare output dictionary
    output_dict = {
        'formula': result['initial_formula'],
        'sqs_structures': {
            name: data['structure'].get_dict()
            for name, data in result['sqs_structures'].items()
        }
    }

    # Write output JSON
    with open('output.json', 'w') as f:
        json.dump(output_dict, f)
except Exception as e:
    # Write error to output JSON
    with open('output.json', 'w') as f:
        json.dump({'error': str(e)}, f)