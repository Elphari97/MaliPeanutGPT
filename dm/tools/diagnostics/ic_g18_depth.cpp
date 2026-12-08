// Standalone Android Vulkan depth readback. No renderer or swapchain dependency.
#define VK_NO_PROTOTYPES
#include <vulkan/vulkan.h>
#include <adrenotools/driver.h>
#include <adrenotools/priv.h>
#include <dlfcn.h>

#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

namespace {
constexpr uint32_t size = 128;
constexpr VkFormat format = VK_FORMAT_D24_UNORM_S8_UINT;
constexpr VkDeviceSize bytes = size * size * sizeof(uint32_t);
constexpr VkImageAspectFlags ds = VK_IMAGE_ASPECT_DEPTH_BIT | VK_IMAGE_ASPECT_STENCIL_BIT;

void require(bool cond, const char* message) {
    if (!cond) { std::fprintf(stderr, "%s\n", message); std::exit(1); }
}

void check(VkResult result, const char* operation) {
    if (result != VK_SUCCESS) {
        std::fprintf(stderr, "%s returned %d\n", operation, result);
        std::exit(1);
    }
}
#define CHECK(call) check((call), #call)

template<class T> T create(VkStructureType type) {
    T value{};
    value.sType = type;
    return value;
}

template<class T> T symbol(void* library, const char* name) {
    auto pointer = reinterpret_cast<T>(dlsym(library, name));
    require(pointer != nullptr, name);
    return pointer;
}

void* open_loader(char mode, const char* hook_dir, const char* driver_dir) {
    if (mode == 'C') {
        void* loader = dlopen("libvulkan.so", RTLD_NOW | RTLD_LOCAL);
        require(loader != nullptr, "system libvulkan.so unavailable");
        return loader;
    }
    void* adreno = dlopen("libnxadreno.so", RTLD_NOW | RTLD_LOCAL);
    require(adreno != nullptr, "diagnostic copy of libnxadreno.so unavailable");
    auto open_custom = symbol<decltype(&adrenotools_open_libvulkan)>(adreno, "adrenotools_open_libvulkan");
    void* loader = open_custom(RTLD_NOW, ADRENOTOOLS_DRIVER_CUSTOM, nullptr, hook_dir,
                               driver_dir, "libvulkan_panfrost.so", nullptr, nullptr);
    require(loader != nullptr, "custom loader could not open Faux123");
    return loader;
}

struct Vertex { float position[4]; float distance[2]; };
static_assert(sizeof(Vertex) == 24);
struct Fixture { uint32_t mask; std::vector<Vertex> vertices; };

std::vector<Fixture> load_fixtures(const std::string& path) {
    std::ifstream file(path + "/cases.bin", std::ios::binary);
    auto word = [&] {
        uint32_t n{};
        file.read(reinterpret_cast<char*>(&n), sizeof(n));
        require(bool(file), "invalid or missing cases.bin");
        return n;
    };
    uint32_t count = word();
    require(count == 8, "unexpected case count");
    std::vector<Fixture> fixtures;
    for (uint32_t i = 0; i < count; ++i) {
        uint32_t mask = word(), vertices = word();
        require(mask == 0 || mask == 1 || mask == 3, "unexpected mask");
        require(vertices == 3 || vertices == 6, "unexpected vertex count");
        std::vector<Vertex> data(vertices);
        file.read(reinterpret_cast<char*>(data.data()), vertices * sizeof(Vertex));
        require(bool(file), "truncated vertex data");
        fixtures.push_back({mask, std::move(data)});
    }
    require(file.peek() == EOF, "trailing data in cases.bin");
    return fixtures;
}

std::vector<uint32_t> load_shader(const std::string& path) {
    std::ifstream file(path, std::ios::binary | std::ios::ate);
    require(bool(file), "failed to open SPIR-V fixture");
    const auto length = file.tellg();
    require(length > 20 && length % 4 == 0 && length < 65536, "invalid SPIR-V size");
    file.seekg(0);
    std::vector<uint32_t> data(static_cast<size_t>(length) / 4);
    file.read(reinterpret_cast<char*>(data.data()), length);
    require(bool(file) && data[0] == 0x07230203 && data[1] == 0x00010300, "expected SPIR-V 1.3 header");
    return data;
}
} // namespace

int main(int argc, char** argv) {
    require(argc == 4 || argc == 6, "usage: depth A|B|C inputs output [hook-dir/ driver-dir/]");
    require(std::strlen(argv[1]) == 1 && std::strchr("ABC", argv[1][0]), "invalid mode");
    const char mode = argv[1][0];
    require(argc == (mode == 'C' ? 4 : 6), "Faux123 modes require explicit hook and driver directories");
    constexpr uint32_t api = VK_API_VERSION_1_3;
    std::setvbuf(stdout, nullptr, _IOLBF, 0);
    const std::string input = argv[2], output = argv[3];
    auto fixtures = load_fixtures(input);

    auto gipa = symbol<PFN_vkGetInstanceProcAddr>(open_loader(mode, argc == 6 ? argv[4] : nullptr,
                                                                  argc == 6 ? argv[5] : nullptr), "vkGetInstanceProcAddr");
    auto make_instance = reinterpret_cast<PFN_vkCreateInstance>(gipa(VK_NULL_HANDLE, "vkCreateInstance"));
    require(make_instance != nullptr, "vkCreateInstance unavailable");
    auto app = create<VkApplicationInfo>(VK_STRUCTURE_TYPE_APPLICATION_INFO);
    app.pApplicationName = "IC-G18 standalone depth";
    app.apiVersion = api;
    auto ici = create<VkInstanceCreateInfo>(VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO);
    ici.pApplicationInfo = &app;
    VkInstance instance{};
    CHECK(make_instance(&ici, nullptr, &instance));
#define INSTANCE(f) auto f = reinterpret_cast<PFN_##f>(gipa(instance, #f)); require(f != nullptr, #f)
    INSTANCE(vkDestroyInstance);
    INSTANCE(vkEnumeratePhysicalDevices);
    INSTANCE(vkGetPhysicalDeviceProperties2);
    INSTANCE(vkGetPhysicalDeviceFeatures);
    INSTANCE(vkGetPhysicalDeviceQueueFamilyProperties);
    INSTANCE(vkGetPhysicalDeviceImageFormatProperties);
    INSTANCE(vkGetPhysicalDeviceMemoryProperties);
    INSTANCE(vkCreateDevice);
    INSTANCE(vkGetDeviceProcAddr);

    uint32_t count = 1;
    VkPhysicalDevice physical{};
    CHECK(vkEnumeratePhysicalDevices(instance, &count, &physical));
    require(count == 1, "expected exactly one accessible physical device");
    auto driver = create<VkPhysicalDeviceDriverProperties>(VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES);
    auto p = create<VkPhysicalDeviceProperties2>(VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2);
    p.pNext = &driver;
    vkGetPhysicalDeviceProperties2(physical, &p);
    VkPhysicalDeviceFeatures support{};
    vkGetPhysicalDeviceFeatures(physical, &support);
    const auto& lim = p.properties.limits;
    std::printf("mode=%c driverID=%u driver=%s info=%s device=%s api=0x%x version=0x%x\n", mode, driver.driverID,
                driver.driverName, driver.driverInfo, p.properties.deviceName, p.properties.apiVersion, p.properties.driverVersion);
    std::printf("advertised clip=%u cull=%u maxClip=%u maxCull=%u maxCombined=%u maxVSOut=%u maxFSIn=%u subpixelBits=%u\n",
                support.shaderClipDistance, support.shaderCullDistance, lim.maxClipDistances, lim.maxCullDistances,
                lim.maxCombinedClipAndCullDistances, lim.maxVertexOutputComponents, lim.maxFragmentInputComponents,
                lim.subPixelPrecisionBits);
    require(p.properties.apiVersion >= api, "driver API below Vulkan 1.3");
    require(mode == 'C' ? driver.driverID == VK_DRIVER_ID_ARM_PROPRIETARY && std::strstr(driver.driverInfo,"r49p1") :
                         driver.driverID == VK_DRIVER_ID_MESA_PANVK && std::strstr(driver.driverInfo,"609e653f61"),
            "driver identity mismatch; no fallback is allowed");
    if (mode == 'A') {
        require(support.shaderClipDistance && lim.maxClipDistances >= 2 && lim.maxCombinedClipAndCullDistances >= 2,
                "Faux123 cannot legally enable two ClipDistance planes");
    } else {
        require(lim.maxVertexOutputComponents >= 70 && lim.maxFragmentInputComponents >= 70,
                "location 17 components 0/1 outside feature limits");
    }

    constexpr VkImageUsageFlags usage = VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
    VkImageFormatProperties fprops{};
    CHECK(vkGetPhysicalDeviceImageFormatProperties(physical, format, VK_IMAGE_TYPE_2D, VK_IMAGE_TILING_OPTIMAL, usage, 0, &fprops));
    require(fprops.maxExtent.width >= size && fprops.maxExtent.height >= size && (fprops.sampleCounts & VK_SAMPLE_COUNT_1_BIT),
            "required single-sample D24S8 depth/copy image unsupported");
    std::printf("format=D24_UNORM_S8_UINT extent=%ux%u samples=1 depthCompare=GEQUAL depthClear=0 depthWrite=1 stencilTest=0\n",size,size);
    vkGetPhysicalDeviceQueueFamilyProperties(physical, &count, nullptr);
    std::vector<VkQueueFamilyProperties> families(count);
    vkGetPhysicalDeviceQueueFamilyProperties(physical, &count, families.data());
    uint32_t family = 0;
    while (family < count && !(families[family].queueFlags & VK_QUEUE_GRAPHICS_BIT)) ++family;
    require(family < count && families[family].queueCount, "no graphics queue");
    float priority = 1;
    auto qci = create<VkDeviceQueueCreateInfo>(VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO);
    qci.queueFamilyIndex = family;
    qci.queueCount = 1;
    qci.pQueuePriorities = &priority;
    VkPhysicalDeviceFeatures enable{};
    enable.shaderClipDistance = mode == 'A';
    auto dci = create<VkDeviceCreateInfo>(VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO);
    dci.queueCreateInfoCount = 1;
    dci.pQueueCreateInfos = &qci;
    dci.pEnabledFeatures = &enable;
    VkDevice dev{};
    CHECK(vkCreateDevice(physical, &dci, nullptr, &dev));
    std::printf("vkCreateDevice=0 enabled clip=%u cull=%u GPL=0 queueFamily=%u\n", enable.shaderClipDistance, enable.shaderCullDistance, family);

#define DEVICE(f) auto f = reinterpret_cast<PFN_##f>(vkGetDeviceProcAddr(dev, #f)); require(f != nullptr, #f)
    DEVICE(vkGetDeviceQueue); DEVICE(vkDestroyDevice);
    DEVICE(vkCreateImage); DEVICE(vkDestroyImage); DEVICE(vkGetImageMemoryRequirements); DEVICE(vkBindImageMemory);
    DEVICE(vkCreateImageView); DEVICE(vkDestroyImageView);
    DEVICE(vkCreateBuffer); DEVICE(vkDestroyBuffer); DEVICE(vkGetBufferMemoryRequirements); DEVICE(vkBindBufferMemory);
    DEVICE(vkAllocateMemory); DEVICE(vkFreeMemory); DEVICE(vkMapMemory); DEVICE(vkUnmapMemory);
    DEVICE(vkCreateRenderPass); DEVICE(vkDestroyRenderPass); DEVICE(vkCreateFramebuffer); DEVICE(vkDestroyFramebuffer);
    DEVICE(vkCreatePipelineLayout); DEVICE(vkDestroyPipelineLayout); DEVICE(vkCreateGraphicsPipelines); DEVICE(vkDestroyPipeline);
    DEVICE(vkCreateShaderModule); DEVICE(vkDestroyShaderModule);
    DEVICE(vkCreateCommandPool); DEVICE(vkDestroyCommandPool); DEVICE(vkAllocateCommandBuffers); DEVICE(vkResetCommandBuffer);
    DEVICE(vkBeginCommandBuffer); DEVICE(vkEndCommandBuffer);
    DEVICE(vkCmdBeginRenderPass); DEVICE(vkCmdEndRenderPass); DEVICE(vkCmdBindPipeline); DEVICE(vkCmdBindVertexBuffers);
    DEVICE(vkCmdDraw); DEVICE(vkCmdPipelineBarrier); DEVICE(vkCmdCopyImageToBuffer);
    DEVICE(vkCreateFence); DEVICE(vkDestroyFence); DEVICE(vkWaitForFences); DEVICE(vkResetFences); DEVICE(vkQueueSubmit);

    VkQueue queue{};
    vkGetDeviceQueue(dev, family, 0, &queue);
    VkPhysicalDeviceMemoryProperties mp{};
    vkGetPhysicalDeviceMemoryProperties(physical, &mp);
    auto alloc = [&](VkMemoryRequirements req, VkMemoryPropertyFlags flags) {
        uint32_t m = 0;
        while (m < mp.memoryTypeCount && (!(req.memoryTypeBits & (1u << m)) ||
               (mp.memoryTypes[m].propertyFlags & flags) != flags)) ++m;
        require(m < mp.memoryTypeCount, "no compatible memory type");
        auto mai = create<VkMemoryAllocateInfo>(VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO);
        mai.allocationSize = req.size;
        mai.memoryTypeIndex = m;
        VkDeviceMemory mem{};
        CHECK(vkAllocateMemory(dev, &mai, nullptr, &mem));
        return mem;
    };
    struct Buffer { VkBuffer handle; VkDeviceMemory mem; void* ptr; };
    auto buffer = [&](VkDeviceSize length, VkBufferUsageFlags use) {
        auto info = create<VkBufferCreateInfo>(VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO);
        info.size = length;
        info.usage = use;
        info.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
        Buffer b{};
        CHECK(vkCreateBuffer(dev, &info, nullptr, &b.handle));
        VkMemoryRequirements req{};
        vkGetBufferMemoryRequirements(dev, b.handle, &req);
        b.mem = alloc(req, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
        CHECK(vkBindBufferMemory(dev, b.handle, b.mem, 0));
        CHECK(vkMapMemory(dev, b.mem, 0, VK_WHOLE_SIZE, 0, &b.ptr));
        return b;
    };
    const auto vertex = buffer(6 * sizeof(Vertex), VK_BUFFER_USAGE_VERTEX_BUFFER_BIT);
    const auto readback = buffer(bytes, VK_BUFFER_USAGE_TRANSFER_DST_BIT);
    auto im = create<VkImageCreateInfo>(VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO);
    im.imageType = VK_IMAGE_TYPE_2D;
    im.format = format;
    im.extent = {size, size, 1};
    im.mipLevels = im.arrayLayers = 1;
    im.samples = VK_SAMPLE_COUNT_1_BIT;
    im.tiling = VK_IMAGE_TILING_OPTIMAL;
    im.usage = usage;
    im.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    VkImage depth{};
    CHECK(vkCreateImage(dev, &im, nullptr, &depth));
    VkMemoryRequirements depth_req{};
    vkGetImageMemoryRequirements(dev, depth, &depth_req);
    VkDeviceMemory depth_mem = alloc(depth_req, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    CHECK(vkBindImageMemory(dev, depth, depth_mem, 0));
    auto vi = create<VkImageViewCreateInfo>(VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO);
    vi.image = depth;
    vi.viewType = VK_IMAGE_VIEW_TYPE_2D;
    vi.format = format;
    vi.subresourceRange = {ds, 0, 1, 0, 1};
    VkImageView view{};
    CHECK(vkCreateImageView(dev, &vi, nullptr, &view));

    constexpr auto depth_layout = VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL;
    constexpr auto transfer_layout = VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
    const VkAttachmentDescription attachment{0, format, VK_SAMPLE_COUNT_1_BIT, VK_ATTACHMENT_LOAD_OP_CLEAR,
        VK_ATTACHMENT_STORE_OP_STORE, VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE,
        VK_IMAGE_LAYOUT_UNDEFINED, depth_layout};
    const VkAttachmentReference depth_ref{0, depth_layout};
    VkSubpassDescription sp{};
    sp.pipelineBindPoint = VK_PIPELINE_BIND_POINT_GRAPHICS;
    sp.pDepthStencilAttachment = &depth_ref;
    auto rpi = create<VkRenderPassCreateInfo>(VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO);
    rpi.attachmentCount = rpi.subpassCount = 1;
    rpi.pAttachments = &attachment;
    rpi.pSubpasses = &sp;
    VkRenderPass rp{};
    CHECK(vkCreateRenderPass(dev, &rpi, nullptr, &rp));
    auto fbi = create<VkFramebufferCreateInfo>(VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO);
    fbi.renderPass = rp;
    fbi.attachmentCount = fbi.layers = 1;
    fbi.pAttachments = &view;
    fbi.width = fbi.height = size;
    VkFramebuffer fb{};
    CHECK(vkCreateFramebuffer(dev, &fbi, nullptr, &fb));
    auto pli = create<VkPipelineLayoutCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO);
    VkPipelineLayout layout{};
    CHECK(vkCreatePipelineLayout(dev, &pli, nullptr, &layout));

    auto shader = [&](const std::string& name) {
        auto words = load_shader(input + "/" + name);
        auto info = create<VkShaderModuleCreateInfo>(VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO);
        info.codeSize = words.size() * sizeof(uint32_t);
        info.pCode = words.data();
        VkShaderModule m{};
        CHECK(vkCreateShaderModule(dev, &info, nullptr, &m));
        return m;
    };
    const VkRect2D rect{{0,0},{size,size}};
    auto pipeline = [&](uint32_t mask) {
        VkPipelineShaderStageCreateInfo stages[2]{};
        const std::string index = std::to_string(mask);
        const unsigned stages_count = mode == 'A' ? 1u : 2u;
        for (unsigned i = 0; i < stages_count; ++i) {
            auto& s = stages[i];
            s.sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
            s.stage = i ? VK_SHADER_STAGE_FRAGMENT_BIT : VK_SHADER_STAGE_VERTEX_BIT;
            s.module = shader(i ? "emu" + index + ".fs.spv" : mode == 'A' ? "native" + index + ".vs.spv" : "emu.vs.spv");
            s.pName = "main";
        }
        const VkVertexInputBindingDescription binding{0,sizeof(Vertex),VK_VERTEX_INPUT_RATE_VERTEX};
        const VkVertexInputAttributeDescription attributes[]{{0,0,VK_FORMAT_R32G32B32A32_SFLOAT,0},
                                                               {1,0,VK_FORMAT_R32G32_SFLOAT,16}};
        auto vin = create<VkPipelineVertexInputStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO);
        vin.vertexBindingDescriptionCount = 1;
        vin.vertexAttributeDescriptionCount = 2;
        vin.pVertexBindingDescriptions = &binding;
        vin.pVertexAttributeDescriptions = attributes;
        auto ia = create<VkPipelineInputAssemblyStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO);
        ia.topology = VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST;
        const VkViewport vp{0,0,size,size,0,1};
        auto views = create<VkPipelineViewportStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO);
        views.viewportCount = views.scissorCount = 1;
        views.pViewports = &vp;
        views.pScissors = &rect;
        auto raster = create<VkPipelineRasterizationStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO);
        raster.polygonMode = VK_POLYGON_MODE_FILL;
        raster.frontFace = VK_FRONT_FACE_COUNTER_CLOCKWISE;
        raster.lineWidth = 1;
        auto ms = create<VkPipelineMultisampleStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO);
        ms.rasterizationSamples = VK_SAMPLE_COUNT_1_BIT;
        auto d = create<VkPipelineDepthStencilStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO);
        d.depthTestEnable = d.depthWriteEnable = VK_TRUE;
        d.depthCompareOp = VK_COMPARE_OP_GREATER_OR_EQUAL;
        auto blend = create<VkPipelineColorBlendStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO);
        auto pi = create<VkGraphicsPipelineCreateInfo>(VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO);
        pi.stageCount = stages_count;
        pi.pStages = stages;
        pi.pVertexInputState = &vin;
        pi.pInputAssemblyState = &ia;
        pi.pViewportState = &views;
        pi.pRasterizationState = &raster;
        pi.pMultisampleState = &ms;
        pi.pDepthStencilState = &d;
        pi.pColorBlendState = &blend;
        pi.layout = layout;
        pi.renderPass = rp;
        VkPipeline ps{};
        std::printf("vkCreateGraphicsPipelines enter mask=0x%x stages=%u cache=NULL\n", mask, stages_count);
        CHECK(vkCreateGraphicsPipelines(dev, VK_NULL_HANDLE, 1, &pi, nullptr, &ps));
        std::printf("vkCreateGraphicsPipelines exit mask=0x%x result=0\n", mask);
        for (unsigned i = 0; i < stages_count; ++i) vkDestroyShaderModule(dev, stages[i].module, nullptr);
        return ps;
    };

    auto pci = create<VkCommandPoolCreateInfo>(VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO);
    pci.flags = VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;
    pci.queueFamilyIndex = family;
    VkCommandPool pool{};
    CHECK(vkCreateCommandPool(dev, &pci, nullptr, &pool));
    auto cai = create<VkCommandBufferAllocateInfo>(VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO);
    cai.commandPool = pool;
    cai.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
    cai.commandBufferCount = 1;
    VkCommandBuffer cb{};
    CHECK(vkAllocateCommandBuffers(dev, &cai, &cb));
    auto fi = create<VkFenceCreateInfo>(VK_STRUCTURE_TYPE_FENCE_CREATE_INFO);
    VkFence fence{};
    CHECK(vkCreateFence(dev, &fi, nullptr, &fence));
    std::array<VkPipeline,4> pipelines{};
    for (unsigned i = 0; i < fixtures.size(); ++i) {
        const auto& f = fixtures[i];
        if (!pipelines[f.mask]) pipelines[f.mask] = pipeline(f.mask);
        std::memcpy(vertex.ptr, f.vertices.data(), f.vertices.size() * sizeof(Vertex));
        for (unsigned repeat = 0; repeat < 2; ++repeat) {
            CHECK(vkResetCommandBuffer(cb, 0));
            auto begin = create<VkCommandBufferBeginInfo>(VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO);
            begin.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
            CHECK(vkBeginCommandBuffer(cb, &begin));
            VkClearValue clear{};
            clear.depthStencil.depth = 0;
            auto rbegin = create<VkRenderPassBeginInfo>(VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO);
            rbegin.renderPass = rp;
            rbegin.framebuffer = fb;
            rbegin.renderArea = rect;
            rbegin.clearValueCount = 1;
            rbegin.pClearValues = &clear;
            vkCmdBeginRenderPass(cb, &rbegin, VK_SUBPASS_CONTENTS_INLINE);
            vkCmdBindPipeline(cb, VK_PIPELINE_BIND_POINT_GRAPHICS, pipelines[f.mask]);
            constexpr VkDeviceSize offset = 0;
            vkCmdBindVertexBuffers(cb, 0, 1, &vertex.handle, &offset);
            for (uint32_t v = 0; v < f.vertices.size(); v += 3) vkCmdDraw(cb, 3, 1, v, 0);
            vkCmdEndRenderPass(cb);
            auto image_barrier = create<VkImageMemoryBarrier>(VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER);
            image_barrier.srcAccessMask = VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT;
            image_barrier.dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
            image_barrier.oldLayout = depth_layout;
            image_barrier.newLayout = transfer_layout;
            image_barrier.srcQueueFamilyIndex = image_barrier.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
            image_barrier.image = depth;
            image_barrier.subresourceRange = vi.subresourceRange;
            vkCmdPipelineBarrier(cb, VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT | VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT,
                                 VK_PIPELINE_STAGE_TRANSFER_BIT, 0, 0, nullptr, 0, nullptr, 1, &image_barrier);
            const VkBufferImageCopy copy{0,0,0,{VK_IMAGE_ASPECT_DEPTH_BIT,0,0,1},{0,0,0},{size,size,1}};
            vkCmdCopyImageToBuffer(cb, depth, transfer_layout, readback.handle, 1, &copy);
            auto host_barrier = create<VkBufferMemoryBarrier>(VK_STRUCTURE_TYPE_BUFFER_MEMORY_BARRIER);
            host_barrier.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
            host_barrier.dstAccessMask = VK_ACCESS_HOST_READ_BIT;
            host_barrier.srcQueueFamilyIndex = host_barrier.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
            host_barrier.buffer = readback.handle;
            host_barrier.size = bytes;
            vkCmdPipelineBarrier(cb, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_HOST_BIT,
                                 0, 0, nullptr, 1, &host_barrier, 0, nullptr);
            CHECK(vkEndCommandBuffer(cb));
            auto submit = create<VkSubmitInfo>(VK_STRUCTURE_TYPE_SUBMIT_INFO);
            submit.commandBufferCount = 1;
            submit.pCommandBuffers = &cb;
            CHECK(vkResetFences(dev, 1, &fence));
            CHECK(vkQueueSubmit(queue, 1, &submit, fence));
            CHECK(vkWaitForFences(dev, 1, &fence, VK_TRUE, 10'000'000'000ull));
            std::string path = output + "/" + mode + "_" + std::to_string(i) + "_" + std::to_string(repeat) + ".d24";
            std::ofstream capture(path, std::ios::binary);
            capture.write(static_cast<const char*>(readback.ptr), bytes);
            capture.close();
            require(bool(capture), "writeback artifact could not be saved");
            std::printf("case=%u repetition=%u mask=0x%x vertices=%zu raw=%s\n", i, repeat, f.mask, f.vertices.size(), path.c_str());
        }
    }
    vkDestroyFence(dev, fence, nullptr);
    vkDestroyCommandPool(dev, pool, nullptr);
    for (auto pso : pipelines) if (pso) vkDestroyPipeline(dev, pso, nullptr);
    vkDestroyPipelineLayout(dev, layout, nullptr);
    vkDestroyFramebuffer(dev, fb, nullptr);
    vkDestroyRenderPass(dev, rp, nullptr);
    vkDestroyImageView(dev, view, nullptr);
    vkDestroyImage(dev, depth, nullptr);
    vkFreeMemory(dev, depth_mem, nullptr);
    for (const auto& b : {vertex, readback}) {
        vkUnmapMemory(dev, b.mem);
        vkDestroyBuffer(dev, b.handle, nullptr);
        vkFreeMemory(dev, b.mem, nullptr);
    }
    vkDestroyDevice(dev, nullptr);
    vkDestroyInstance(instance, nullptr);
}
