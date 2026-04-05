import io
import cv2
import numpy as np
import pydicom
from skimage.filters import threshold_otsu
from scipy import ndimage

import math
import struct
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian

def process_dicom(dicom_bytes: bytes):
    """
    Translates MATLAB script for metal artifact reduction.
    Now equipped with an advanced reverse-engineered parser for NNTViewer (.a000) raw binary slices!
    """
    img = None
    dataset = None
    
    # 1. Detect if it is NNTViewer Proprietary Raw Format (.a000)
    if b"CNNTImg" in dicom_bytes[:50]:
        try:
            # Offset 17 holds a uint32 defining pixel buffer size in bytes
            pixel_size = struct.unpack("<I", dicom_bytes[17:21])[0]
            dim = int(math.sqrt(pixel_size // 2)) # Assuming uniform square CBCT slice
            
            if dim * dim * 2 == pixel_size:
                raw_pixels = dicom_bytes[-pixel_size:]
                img = np.frombuffer(raw_pixels, dtype=np.uint16).astype(float).reshape((dim, dim))
                print(f"Decoded NNT Viewer file matrix: {dim}x{dim}")
        except Exception as e:
            print("Failed to decode NNT raw header.", e)
            pass
            
    # 2. If it's a standard DICOM
    if img is None:
        try:
            dataset = pydicom.dcmread(io.BytesIO(dicom_bytes), force=True)
            if hasattr(dataset, 'pixel_array'):
                img = dataset.pixel_array.astype(float)
        except:
            pass

    if img is None:
        return None, None
        
    # --- MATLAB Algorithm: Radiographic Window Leveling (Normalization to 0-255) ---
    # Metal artifacts cause extreme pixel values that compress all healthy tissue to black.
    # By clipping the highest percentile, we dramatically boost visual contrast!
    img_min = np.percentile(img, 1)
    img_max = np.percentile(img, 99.8) # Ignore top 0.2% metal spikes
    
    img_clipped = np.clip(img, img_min, img_max)
    
    if img_max > img_min:
        img_gray_norm = (img_clipped - img_min) / (img_max - img_min)
    else:
        img_gray_norm = img_clipped - img_min
        
    img_gray = np.clip(img_gray_norm * 255, 0, 255).astype(np.uint8)
    
    # --- MATLAB Algorithm: Logic ---
    otsu_thresh = threshold_otsu(img_gray)
    normalized_otsu = otsu_thresh / 255.0
    threshold = (normalized_otsu * 255) + 127
    
    metal_mask = img_gray > threshold
    metal_mask_uint8 = metal_mask.astype(np.uint8) * 255
    
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    closed_mask = cv2.morphologyEx(metal_mask_uint8, cv2.MORPH_CLOSE, se)
    filled_mask = ndimage.binary_fill_holes(closed_mask > 0)
    filled_mask_uint8 = filled_mask.astype(np.uint8) * 255
    
    img_inpaint = cv2.inpaint(img_gray, filled_mask_uint8, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
    img_filtered = cv2.bilateralFilter(img_inpaint, d=7, sigmaColor=7.991, sigmaSpace=7)
    
    final_img = img_gray.copy()
    subset = img_filtered[filled_mask].astype(np.int32) - int(normalized_otsu * 127)
    final_img[filled_mask] = np.clip(subset, 0, 255).astype(np.uint8)
    
    # Restoring to 16-bit
    final_img_16 = final_img.astype(np.uint16) * 256
    preview_png = cv2.cvtColor(final_img, cv2.COLOR_GRAY2BGR)
    
    # 3. Export as a STANDARD DICOM (even if inputted as NNT raw)
    if dataset is None or not hasattr(dataset, 'PixelData'):
        # Generate a minimal compliant DICOM template from scratch
        file_meta = FileMetaDataset()
        file_meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.2"
        file_meta.MediaStorageSOPInstanceUID = "1.2.3"
        file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
        dataset = FileDataset(None, {}, file_meta=file_meta, preamble=b"\x00" * 128)
        dataset.PatientName = "NNT_EXPORT_CLEANED"
        dataset.PatientID = "12345"
        dataset.Modality = "CT"
        dataset.SamplesPerPixel = 1
        dataset.PhotometricInterpretation = "MONOCHROME2"
        dataset.PixelRepresentation = 0
        dataset.HighBit = 15
        dataset.BitsStored = 16
        dataset.BitsAllocated = 16
        dataset.Rows, dataset.Columns = final_img_16.shape
        dataset.is_little_endian = True
        dataset.is_implicit_VR = False

    dataset.PixelData = final_img_16.tobytes()
    dataset.Rows, dataset.Columns = final_img_16.shape
    
    output_dicom_bytes = io.BytesIO()
    pydicom.dcmwrite(output_dicom_bytes, dataset)
    
    return preview_png, output_dicom_bytes.getvalue()

def process_image(img: np.ndarray) -> np.ndarray:
    """
    Mock pipeline tuned based on user feedback:
    - Stop metal artifacts from "spreading"
    - Convert them to a gray color cleanly instead of blurring out features
    """
    print("Processing image using OpenCV mock pipeline (Refined Gray Fill)...")
    
    # 1. Artifact Detection
    # Convert image to grayscale to find bright spots
    gray_channel = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # We use a very strict threshold (245 out of 255) so it ONLY grabs extreme 
    # white metal, dodging the healthy tooth enamel next to it.
    _, mask = cv2.threshold(gray_channel, 245, 255, cv2.THRESH_BINARY)
    
    # 2. Replacing the Artifact ("converting them to gray color")
    # Instead of dilating and smudging ("spreading"), we precisely dim 
    # just the mask. We create a soft alpha mask so the edges blend gracefully.
    soft_mask = cv2.GaussianBlur(mask, (5, 5), 0) / 255.0
    soft_mask = soft_mask[:, :, None] # Expand to 3 channels for RGB math
    
    # We define a neutral, tooth-like gray color
    target_gray = np.full_like(img, [120, 120, 120])
    
    # Mathematically blend the original image and the flat gray where the metal was
    cleaned_img = (img * (1 - soft_mask) + target_gray * soft_mask).astype(np.uint8)
    
    # 3. Smoothing the texture
    # To stop it from looking like a flatly colored block and "make it good", 
    # we apply a light blur over just those injected gray pixels to merge the texture.
    blurred_texture = cv2.GaussianBlur(cleaned_img, (7, 7), 0)
    cleaned_img = (cleaned_img * (1 - soft_mask) + blurred_texture * soft_mask).astype(np.uint8)
    
    # 4. Final Post-processing (CLAHE Contrast Enhancement)
    # Brightens the overall healthy teeth without affecting our new gray spots.
    lab = cv2.cvtColor(cleaned_img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    # Use a mild clipLimit so we don't accidentally over-expose
    clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
    cl = clahe.apply(l)
    
    limg = cv2.merge((cl, a, b))
    final_output = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
    
    return final_output
