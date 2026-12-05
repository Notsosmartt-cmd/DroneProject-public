#!/bin/bash
# Make INT8 copies of an Ultralytics NCNN model with ncnn's tools (built by build_ncnn_tools.sh, in WSL or on the Pi).
#   bash quantize_ncnn_int8.sh <fp32_model_dir> <calib_image_dir> <size> <out_prefix> [head_layers=25]
# Writes <out_prefix>_int8_ncnn_model (every conv INT8) and <out_prefix>_int8head_ncnn_model (detection head left in
# float: the last <head_layers> conv layers, 25 for YOLO11n = 3 scales x 8 convs + the DFL decoder).
# Calibration images should already be letterboxed to <size> x <size> (prep_calib.py), and should not be test images.
# Environment: METHOD=kl|aciq|eq (ncnn2table calibration, default kl); FLOAT_FIRST=1 also keeps the first conv in float.
set -e
SRC=$1; CAL=$2; S=$3; OUT=$4; HEAD=${5:-25}
METHOD=${METHOD:-kl}
T=${NCNN_TOOLS:-$HOME/ncnn-tools/ncnn/build/tools/quantize}
full=${OUT}_int8_ncnn_model; mixed=${OUT}_int8head_ncnn_model
mkdir -p "$full" "$mixed"
cp "$SRC/metadata.yaml" "$full/"; cp "$SRC/metadata.yaml" "$mixed/"
ls "$CAL"/*.jpg > "$full/calib_list.txt"
"$T/ncnn2table" "$SRC/model.ncnn.param" "$SRC/model.ncnn.bin" "$full/calib_list.txt" "$full/model.table" \
  mean=[0,0,0] norm=[0.00392157,0.00392157,0.00392157] shape=[$S,$S,3] pixel=RGB thread=16 method=$METHOD > "$full/table.log" 2>&1
"$T/ncnn2int8" "$SRC/model.ncnn.param" "$SRC/model.ncnn.bin" "$full/model.ncnn.param" "$full/model.ncnn.bin" "$full/model.table" > "$full/int8.log" 2>&1
grep -E '^(Convolution|ConvolutionDepthWise) ' "$SRC/model.ncnn.param" | awk '{print $2}' | tail -n "$HEAD" > "$mixed/float_layers.txt"
[ "${FLOAT_FIRST:-0}" = 1 ] && grep -E '^(Convolution|ConvolutionDepthWise) ' "$SRC/model.ncnn.param" | awk 'NR==1{print $2}' >> "$mixed/float_layers.txt"
awk 'NR==FNR{skip[$1]=1; skip[$1"_param_0"]=1; next} !($1 in skip)' "$mixed/float_layers.txt" "$full/model.table" > "$mixed/model.table"
"$T/ncnn2int8" "$SRC/model.ncnn.param" "$SRC/model.ncnn.bin" "$mixed/model.ncnn.param" "$mixed/model.ncnn.bin" "$mixed/model.table" > "$mixed/int8.log" 2>&1
echo "fp32 $(stat -c%s $SRC/model.ncnn.bin) B; int8 $(stat -c%s $full/model.ncnn.bin) B; int8 with float head $(stat -c%s $mixed/model.ncnn.bin) B"
