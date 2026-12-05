"""Build the isolated IC-G18E color/depth/stencil/storage-counter experiment."""

import argparse
import difflib
from pathlib import Path
import shutil
import subprocess


def build(base_path, original_inputs, ndk, out):
    out.mkdir(parents=True, exist_ok=False)
    original = base_path.read_text(encoding='utf-8')
    source = original

    def edit(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f'Unexpected IC-G18C harness source: {old}')
        source = source.replace(old, new)

    edit('N1|N1c|N2|U1|Uc', 'D|E|L|F|Da|Ea|Fa')
    start = source.index('    require(mode == "N1"')
    end = source.index('    const bool faux', start)
    source = source[:start] + '''    require(mode == "D" || mode == "E" || mode == "L" || mode == "F" ||
                mode == "Da" || mode == "Ea" || mode == "Fa", "invalid variant");
    const bool color = true;
    const bool native = mode[0] == 'D';
    const bool emulated = mode[0] == 'E' || mode[0] == 'L';
    const bool clipped = native || emulated;
''' + source[end:]
    edit('    enable.shaderClipDistance = VK_TRUE;', '''    require(support.fragmentStoresAndAtomics, "fragment stores and atomics unavailable");
    enable.fragmentStoresAndAtomics = VK_TRUE;
    enable.shaderClipDistance = native;''')
    edit('depthWrite=1 stencilTest=0', 'depthWrite=1 stencilTest=1')
    edit('    DEVICE(vkCreateShaderModule);', '''    DEVICE(vkCreateDescriptorSetLayout); DEVICE(vkDestroyDescriptorSetLayout);
    DEVICE(vkCreateDescriptorPool); DEVICE(vkDestroyDescriptorPool); DEVICE(vkAllocateDescriptorSets);
    DEVICE(vkUpdateDescriptorSets); DEVICE(vkCmdBindDescriptorSets);
    DEVICE(vkCreateShaderModule);''')
    edit('    const VkDeviceSize readback_bytes = bytes + (color ? color_bytes : 0);', '''    constexpr VkDeviceSize stencil_offset = bytes + color_bytes;
    constexpr VkDeviceSize stencil_bytes = size * size;
    const VkDeviceSize readback_bytes = stencil_offset + stencil_bytes;
    const auto counters = buffer(2 * sizeof(uint32_t), VK_BUFFER_USAGE_STORAGE_BUFFER_BIT);''')
    edit('VK_ATTACHMENT_STORE_OP_STORE, VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE,\n        VK_IMAGE_LAYOUT_UNDEFINED, depth_layout', 'VK_ATTACHMENT_STORE_OP_STORE, VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_STORE_OP_STORE,\n        VK_IMAGE_LAYOUT_UNDEFINED, depth_layout')
    edit('    VkPipelineLayout layout{};', '''    const VkDescriptorSetLayoutBinding storage_binding{0, VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, 1, VK_SHADER_STAGE_FRAGMENT_BIT, nullptr};
    auto dsli = create<VkDescriptorSetLayoutCreateInfo>(VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO);
    dsli.bindingCount = 1;
    dsli.pBindings = &storage_binding;
    VkDescriptorSetLayout descriptor_layout{};
    CHECK(vkCreateDescriptorSetLayout(dev, &dsli, nullptr, &descriptor_layout));
    const VkDescriptorPoolSize pool_size{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, 1};
    auto dpi = create<VkDescriptorPoolCreateInfo>(VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO);
    dpi.maxSets = dpi.poolSizeCount = 1;
    dpi.pPoolSizes = &pool_size;
    VkDescriptorPool descriptor_pool{};
    CHECK(vkCreateDescriptorPool(dev, &dpi, nullptr, &descriptor_pool));
    auto dsi = create<VkDescriptorSetAllocateInfo>(VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO);
    dsi.descriptorPool = descriptor_pool;
    dsi.descriptorSetCount = 1;
    dsi.pSetLayouts = &descriptor_layout;
    VkDescriptorSet descriptor{};
    CHECK(vkAllocateDescriptorSets(dev, &dsi, &descriptor));
    const VkDescriptorBufferInfo counter_info{counters.handle, 0, VK_WHOLE_SIZE};
    auto descriptor_write = create<VkWriteDescriptorSet>(VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET);
    descriptor_write.dstSet = descriptor;
    descriptor_write.descriptorCount = 1;
    descriptor_write.descriptorType = VK_DESCRIPTOR_TYPE_STORAGE_BUFFER;
    descriptor_write.pBufferInfo = &counter_info;
    vkUpdateDescriptorSets(dev, 1, &descriptor_write, 0, nullptr);
    pli.setLayoutCount = 1;
    pli.pSetLayouts = &descriptor_layout;
    VkPipelineLayout layout{};''')
    edit('        const std::string fragment = mode == "N2" && mask ? "consume" + index + ".fs.spv" :\n                                     color ? "constant.fs.spv" : "noop.fs.spv";', '        const std::string fragment = mode + (emulated ? index : "0") + ".fs.spv";')
    edit('            s.module = shader(i ? fragment : "native" + index + ".vs.spv");', '            s.module = shader(i ? fragment : emulated ? "emu.vs.spv" : "native" + index + ".vs.spv");')
    edit('        d.depthCompareOp = VK_COMPARE_OP_GREATER_OR_EQUAL;', '''        d.depthCompareOp = VK_COMPARE_OP_GREATER_OR_EQUAL;
        d.stencilTestEnable = VK_TRUE;
        d.front = d.back = {VK_STENCIL_OP_KEEP, VK_STENCIL_OP_REPLACE, VK_STENCIL_OP_KEEP,
                            VK_COMPARE_OP_ALWAYS, 0xff, 0xff, 1};''')
    edit('        CHECK(vkResetCommandBuffer(cb, 0));', '''        std::memset(counters.ptr, 0, 2 * sizeof(uint32_t));
        CHECK(vkResetCommandBuffer(cb, 0));''')
    edit('        vkCmdBindPipeline(cb, VK_PIPELINE_BIND_POINT_GRAPHICS, pipelines[mask]);', '''        vkCmdBindPipeline(cb, VK_PIPELINE_BIND_POINT_GRAPHICS, pipelines[mask]);
        vkCmdBindDescriptorSets(cb, VK_PIPELINE_BIND_POINT_GRAPHICS, layout, 0, 1, &descriptor, 0, nullptr);''')
    edit('        if (color) {\n            auto barrier = image_barrier;', '''        auto stencil_copy = copy;
        stencil_copy.bufferOffset = stencil_offset;
        stencil_copy.imageSubresource.aspectMask = VK_IMAGE_ASPECT_STENCIL_BIT;
        vkCmdCopyImageToBuffer(cb, depth, transfer_layout, readback.handle, 1, &stencil_copy);
        if (color) {
            auto barrier = image_barrier;''')
    edit('        CHECK(vkEndCommandBuffer(cb));', '''        auto counter_barrier = host_barrier;
        counter_barrier.srcAccessMask = VK_ACCESS_SHADER_WRITE_BIT;
        counter_barrier.buffer = counters.handle;
        counter_barrier.size = 2 * sizeof(uint32_t);
        vkCmdPipelineBarrier(cb, VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT, VK_PIPELINE_STAGE_HOST_BIT,
                             0, 0, nullptr, 1, &counter_barrier, 0, nullptr);
        CHECK(vkEndCommandBuffer(cb));''')
    edit('        std::printf("case=%u repetition=', '''        std::ofstream stencil(path + ".s8", std::ios::binary);
        stencil.write(static_cast<const char*>(readback.ptr) + stencil_offset, stencil_bytes);
        stencil.close();
        require(bool(stencil), "stencil artifact could not be saved");
        std::ofstream atomic(path + ".atomic", std::ios::binary);
        atomic.write(static_cast<const char*>(counters.ptr), 2 * sizeof(uint32_t));
        atomic.close();
        require(bool(atomic), "atomic artifact could not be saved");
        std::printf("case=%u repetition=''')
    edit('    vkDestroyPipelineLayout(dev, layout, nullptr);', '''    vkDestroyPipelineLayout(dev, layout, nullptr);
    vkDestroyDescriptorPool(dev, descriptor_pool, nullptr);
    vkDestroyDescriptorSetLayout(dev, descriptor_layout, nullptr);''')
    edit('{vertex, readback}', '{vertex, readback, counters}')

    cpp = out / 'side_effects.cpp'
    cpp.write_text(source, encoding='utf-8')
    (out / 'harness.diff').write_text(''.join(difflib.unified_diff(original.splitlines(keepends=True),
        source.splitlines(keepends=True), fromfile=base_path.name, tofile=cpp.name)), encoding='utf-8')
    inputs = out / 'inputs'
    inputs.mkdir()
    for name in ('cases.bin', 'cases.json', 'native0.vs.spv', 'native1.vs.spv', 'native3.vs.spv', 'emu.vs.spv'):
        shutil.copyfile(original_inputs / name, inputs / name)
    tools = ndk / 'shader-tools/windows-x86_64'
    clang = ndk / 'toolchains/llvm/prebuilt/windows-x86_64/bin/clang++.exe'
    with (out / 'build.log').open('w', encoding='utf-8') as log:
        def run(*args):
            command = list(map(str, args))
            log.write(subprocess.list2cmdline(command) + '\n')
            log.flush()
            subprocess.run(command, check=True, stdout=log, stderr=subprocess.STDOUT)

        for mode in ('D', 'E', 'L', 'F', 'Da', 'Ea', 'Fa'):
            emulated = mode[0] in 'EL'
            for mask in (0, 1, 3) if emulated else (0,):
                lines = ['#version 450']
                if mode.endswith('a'):
                    lines.append('layout(early_fragment_tests) in;')
                tests = []
                for index in range(2):
                    if mask & (1 << index):
                        lines.append(f'layout(location=17, component={index}) in float plane{index};')
                        tests.append(f'plane{index} < 0.0')
                clip = f'    if ({" || ".join(tests)}) discard;' if tests else ''
                lines += ['layout(set=0, binding=0, std430) buffer Counters { uint before; uint after; } c;',
                          'layout(location=0) out vec2 color;', 'void main() {']
                if mode[0] != 'L' and clip:
                    lines.append(clip)
                lines.append('    atomicAdd(c.before, 1);')
                if mode[0] == 'L' and clip:
                    lines.append(clip)
                lines += ['    if ((int(gl_FragCoord.x) & 3) == 0) discard;',
                          '    atomicAdd(c.after, 1);', '    color = vec2(11, 22);', '}']
                glsl = inputs / f'{mode}{mask}.frag'
                glsl.write_text('\n'.join(lines) + '\n', encoding='utf-8')
                run(tools/'glslc.exe', '--target-env=vulkan1.3', '--target-spv=spv1.3', glsl,
                    '-o', inputs/f'{mode}{mask}.fs.spv')
        for module in sorted(inputs.glob('*.spv')):
            run(tools/'spirv-val.exe', '--target-env', 'vulkan1.3', module)
            run(tools/'spirv-dis.exe', module, '-o', module.with_suffix('.spvasm'))
        run(clang, '--target=aarch64-linux-android31', '-std=c++17', '-O2', '-Wall', '-Wextra', '-Werror',
            '-static-libstdc++', '-I', 'dm/third_party/vulkan-headers/include', '-I', 'dm/third_party/libadrenotools/include',
            cpp, '-ldl', '-o', out/'side_effects')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('ndk', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    build(args.base, args.inputs, args.ndk, args.out)
