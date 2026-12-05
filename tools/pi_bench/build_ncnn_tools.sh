#!/bin/bash
# Build ncnn's model tools (ncnn2table, ncnn2int8) in WSL. The tools only rewrite model files, so x86 builds are fine.
set -e
mkdir -p ~/ncnn-tools && cd ~/ncnn-tools
if [ ! -d ncnn ]; then
  git clone --depth 1 https://github.com/Tencent/ncnn.git 2>&1 | tail -1
fi
cd ncnn
git log -1 --format='ncnn commit %h %cd' --date=short
git describe --tags 2>/dev/null || true
mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release -DNCNN_VULKAN=OFF -DNCNN_BUILD_TOOLS=ON -DNCNN_BUILD_EXAMPLES=OFF \
  -DNCNN_BUILD_BENCHMARK=OFF -DNCNN_BUILD_TESTS=OFF -DNCNN_PYTHON=OFF > cmake.log 2>&1 || { tail -20 cmake.log; exit 1; }
make -j24 ncnn2table ncnn2int8 > make.log 2>&1 || { tail -30 make.log; exit 1; }
ls -la tools/quantize/ncnn2table tools/quantize/ncnn2int8
