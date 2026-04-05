import torch
import torch.nn as nn
import scipy.io as sio
import os

def create_and_convert():
    print("Preparing a mock Neural Network (.net) file...")
    
    # 1. Define a simple mock Neural Network for the dental image cleaner
    class SimpleDentalNet(nn.Module):
        def __init__(self):
            super(SimpleDentalNet, self).__init__()
            # A simple architecture simulating an image processing net
            self.encoder = nn.Conv2d(3, 16, kernel_size=3, padding=1)
            self.relu = nn.ReLU()
            self.decoder = nn.Conv2d(16, 3, kernel_size=3, padding=1)
            
        def forward(self, x):
            x = self.encoder(x)
            x = self.relu(x)
            x = self.decoder(x)
            return x

    # Initialize the mock model
    model = SimpleDentalNet()
    
    # 2. Save it as a .net file
    net_path = "dental_model.net"
    torch.save(model.state_dict(), net_path)
    print(f"✅ Created mock model and saved as: '{net_path}'")
    
    # 3. Convert the .net file to a .mat file
    print(f"\nConverting '{net_path}' to .mat format...")
    mat_path = "dental_model.mat"
    
    # Load the state dict (simulating reading the .net file)
    try:
        # torch.load securely
        state_dict = torch.load(net_path, map_location='cpu', weights_only=True)
    except Exception:
        # Fallback for older torch versions
        state_dict = torch.load(net_path, map_location='cpu')
        
    mat_dict = {}
    
    # Process the weights and convert to numpy arrays for MATLAB
    for key, value in state_dict.items():
        # MATLAB variable names cannot contain dots, so replace them with underscores
        safe_key = key.replace('.', '_')
        if isinstance(value, torch.Tensor):
            mat_dict[safe_key] = value.numpy()
        else:
            mat_dict[safe_key] = value
            
    # Save as .mat using scipy
    sio.savemat(mat_path, mat_dict)
    print(f"✅ Successfully converted to: '{mat_path}'")

if __name__ == "__main__":
    create_and_convert()
