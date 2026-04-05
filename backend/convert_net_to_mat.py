import torch
import scipy.io as sio
import os
import argparse

def convert_pytorch_net_to_mat(net_path, mat_path):
    """
    Loads a PyTorch model state dictionary (.pt, .pth) and saves it as a MATLAB .mat file.
    """
    if not os.path.exists(net_path):
        print(f"Error: The file '{net_path}' was not found.")
        return

    print(f"Loading '{net_path}'...")
    try:
        # Load the PyTorch model/state_dict
        state_dict = torch.load(net_path, map_location='cpu')
    except Exception as e:
        print(f"Failed to load the model. Error: {e}")
        return

    # Convert tensors to numpy arrays
    mat_dict = {}
    
    # If it's a model with 'state_dict' key instead of raw state_dict
    if isinstance(state_dict, dict) and 'state_dict' in state_dict:
        state_dict = state_dict['state_dict']

    if isinstance(state_dict, dict):
        for key, value in state_dict.items():
            # .mat files don't allow certain characters in keys, replace '.' with '_'
            safe_key = key.replace('.', '_')
            if isinstance(value, torch.Tensor):
                mat_dict[safe_key] = value.numpy()
            else:
                mat_dict[safe_key] = value
    else:
        print("The loaded file does not appear to be a dictionary of tensors.")
        return
            
    # Save as .mat file
    print(f"Saving to '{mat_path}'...")
    try:
        sio.savemat(mat_path, mat_dict)
        print(f"Successfully converted '{net_path}' to '{mat_path}'!")
    except Exception as e:
        print(f"Failed to save .mat file. Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert PyTorch neural net file to .mat file")
    parser.add_argument("net_file", help="Path to the input network file (e.g., model.pth or model.pt)")
    parser.add_argument("mat_file", help="Path to the output .mat file (e.g., model.mat)")
    
    args = parser.parse_args()
    convert_pytorch_net_to_mat(args.net_file, args.mat_file)
