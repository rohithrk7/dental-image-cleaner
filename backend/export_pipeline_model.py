import sys
import os
import torch
import scipy.io as sio

# Ensure we can import the exact model being used in ai_pipeline.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from ai_pipeline import model

def export_pipeline_model():
    print("Exporting the actual CNN from ai_pipeline.py...")
    
    # Get the state dictionary (weights and biases) of the actual model
    state_dict = model.state_dict()
    
    # 1. Save as a PyTorch .net file
    net_path = "pipeline_model.net"
    torch.save(state_dict, net_path)
    print(f"✅ Saved network weights to: '{net_path}'")
    
    # 2. Convert to MATLAB .mat file
    mat_dict = {}
    for key, value in state_dict.items():
        # MATLAB variable names cannot contain dots, so replace them with underscores
        safe_key = key.replace('.', '_')
        mat_dict[safe_key] = value.cpu().numpy()
        
    mat_path = "pipeline_model.mat"
    sio.savemat(mat_path, mat_dict)
    print(f"✅ Converted and saved MATLAB file to: '{mat_path}'")

if __name__ == "__main__":
    export_pipeline_model()
