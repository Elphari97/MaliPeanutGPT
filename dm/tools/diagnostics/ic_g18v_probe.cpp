// IC-G18V Independent Discriminating Vulkan Probe (Stock r49p1 / PanVK G925 / Faux123)
// Standalone offscreen diagnostic; no dependency on production renderer or game APK.
#define VK_NO_PROTOTYPES
#include <vulkan/vulkan.h>
#include <adrenotools/driver.h>
#include <adrenotools/priv.h>
#include <dlfcn.h>

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

namespace {
constexpr uint32_t SIZE = 128;
constexpr VkFormat DEPTH_FMT = VK_FORMAT_D24_UNORM_S8_UINT;
constexpr VkFormat COLOR_FMT = VK_FORMAT_R32G32_SFLOAT;
constexpr VkDeviceSize DEPTH_BYTES = SIZE * SIZE * sizeof(uint32_t);
constexpr VkDeviceSize COLOR_BYTES = SIZE * SIZE * 2 * sizeof(float);
constexpr VkDeviceSize STENCIL_BYTES = SIZE * SIZE;
constexpr VkImageAspectFlags DS_ASPECT = VK_IMAGE_ASPECT_DEPTH_BIT | VK_IMAGE_ASPECT_STENCIL_BIT;

void require(bool cond, const char* msg) {
    if (!cond) { std::fprintf(stderr, "FATAL: %s\n", msg); std::exit(2); }
}

void check(VkResult res, const char* op) {
    if (res != VK_SUCCESS) { std::fprintf(stderr, "VK_ERR: %s -> %d\n", op, res); std::exit(3); }
}
#define CHECK(c) check((c), #c)

template<class T> T mk(VkStructureType sType) { T v{}; v.sType = sType; return v; }

template<class T> T sym(void* lib, const char* name) {
    auto p = reinterpret_cast<T>(dlsym(lib, name));
    require(p != nullptr, name);
    return p;
}

PFN_vkGetInstanceProcAddr open_stock() {
    void* lib = dlopen("libvulkan.so", RTLD_NOW | RTLD_LOCAL);
    require(lib != nullptr, "dlopen libvulkan.so failed");
    return sym<PFN_vkGetInstanceProcAddr>(lib, "vkGetInstanceProcAddr");
}

PFN_vkGetInstanceProcAddr open_direct_icd(const char* driver_dir) {
    std::string path = std::string(driver_dir) + "libvulkan_panfrost.so";
    void* lib = dlopen(path.c_str(), RTLD_NOW | RTLD_LOCAL);
    if (!lib) { std::fprintf(stderr, "dlopen %s failed: %s\n", path.c_str(), dlerror()); std::exit(4); }
    using NegFn = VkResult(VKAPI_PTR*)(uint32_t*);
    auto neg = sym<NegFn>(lib, "vk_icdNegotiateLoaderICDInterfaceVersion");
    uint32_t ver = 5;
    CHECK(neg(&ver));
    require(ver == 5, "ICD interface 5 unavailable");
    std::printf("loader=direct_icd interface=%u path=%s\n", ver, path.c_str());
    return sym<PFN_vkGetInstanceProcAddr>(lib, "vk_icdGetInstanceProcAddr");
}

PFN_vkGetInstanceProcAddr open_faux(const char* hooks_dir, const char* driver_dir) {
    void* adreno = dlopen("libnxadreno.so", RTLD_NOW | RTLD_LOCAL);
    require(adreno != nullptr, "dlopen libnxadreno.so failed");
    auto open_custom = sym<decltype(&adrenotools_open_libvulkan)>(adreno, "adrenotools_open_libvulkan");
    void* loader = open_custom(RTLD_NOW, ADRENOTOOLS_DRIVER_CUSTOM, nullptr, hooks_dir, driver_dir,
                               "libvulkan_panfrost.so", nullptr, nullptr);
    require(loader != nullptr, "adrenotools_open_libvulkan failed");
    std::printf("loader=adrenotools hooks=%s driver=%s\n", hooks_dir, driver_dir);
    return sym<PFN_vkGetInstanceProcAddr>(loader, "vkGetInstanceProcAddr");
}

struct Vertex { float pos[4]; float dist[2]; };
static_assert(sizeof(Vertex) == 24);
struct CaseData { uint32_t mask; std::vector<Vertex> verts; };

std::vector<CaseData> load_cases(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    auto u32 = [&] { uint32_t n{}; f.read(reinterpret_cast<char*>(&n), 4); require(bool(f), "read u32"); return n; };
    uint32_t count = u32();
    require(count > 0 && count <= 16, "bad case count");
    std::vector<CaseData> out;
    for (uint32_t i = 0; i < count; ++i) {
        uint32_t mask = u32(), nv = u32();
        require(nv >= 3 && (nv % 3 == 0), "bad vertex count");
        std::vector<Vertex> v(nv);
        f.read(reinterpret_cast<char*>(v.data()), nv * sizeof(Vertex));
        require(bool(f), "read verts");
        out.push_back({mask, std::move(v)});
    }
    return out;
}

std::vector<uint32_t> load_spv(const std::string& path) {
    std::ifstream f(path, std::ios::binary | std::ios::ate);
    require(bool(f), ("open spv: " + path).c_str());
    auto len = f.tellg();
    require(len > 20 && (len % 4 == 0), "bad spv len");
    f.seekg(0);
    std::vector<uint32_t> w(static_cast<size_t>(len) / 4);
    f.read(reinterpret_cast<char*>(w.data()), len);
    require(bool(f) && w[0] == 0x07230203 && w[1] == 0x00010300, "expected SPIR-V 1.3");
    return w;
}

void write_bin(const std::string& path, const void* data, size_t n) {
    std::ofstream f(path, std::ios::binary);
    f.write(static_cast<const char*>(data), static_cast<std::streamsize>(n));
    f.close();
    require(bool(f), ("write: " + path).c_str());
}
} // namespace

int main(int argc, char** argv) {
    // usage: ic_g18v_probe <S|P|F> <mode> <inputs_dir> <out_dir> <hooks_dir> <driver_dir> <rep>
    require(argc == 8, "usage: ic_g18v_probe S|P|F mode inputs out hooks driver rep");
    const std::string drv = argv[1], mode = argv[2], in_dir = argv[3], out_dir = argv[4];
    const std::string hooks_dir = argv[5], drv_dir = argv[6];
    const unsigned rep = static_cast<unsigned>(std::atoi(argv[7]));
    std::setvbuf(stdout, nullptr, _IOLBF, 0);

    const bool vsonly = (mode == "N_vsonly" || mode == "CULL_vsonly");
    const bool use_clip = (mode == "N_vsonly" || mode == "N_late" || mode == "N_early");
    const bool use_cull = (mode == "CULL_late" || mode == "CULL_vsonly");
    const bool has_fs = !vsonly;

    std::string vs_name, fs_name;
    if (use_clip) vs_name = "vs_native_clip.spv";
    else if (use_cull) vs_name = "vs_native_cull.spv";
    else if (mode == "F") vs_name = "vs_omit.spv";
    else vs_name = "vs_emu.spv";

    if (mode == "E") fs_name = "fs_E.spv";
    else if (mode == "L") fs_name = "fs_L.spv";
    else if (mode == "Ea") fs_name = "fs_Ea.spv";
    else if (mode == "F") fs_name = "fs_F.spv";
    else if (mode == "N_late" || mode == "CULL_late") fs_name = "fs_N_late.spv";
    else if (mode == "N_early") fs_name = "fs_N_early.spv";

    auto cases = load_cases(in_dir + "/cases_v.bin");
    PFN_vkGetInstanceProcAddr gipa = nullptr;
    if (drv == "S") gipa = open_stock();
    else if (drv == "P") gipa = open_direct_icd(drv_dir.c_str());
    else if (drv == "F") gipa = open_faux(hooks_dir.c_str(), drv_dir.c_str());
    else require(false, "invalid driver key");

    auto vkCreateInstance = reinterpret_cast<PFN_vkCreateInstance>(gipa(VK_NULL_HANDLE, "vkCreateInstance"));
    require(vkCreateInstance != nullptr, "vkCreateInstance");
    auto app = mk<VkApplicationInfo>(VK_STRUCTURE_TYPE_APPLICATION_INFO);
    app.pApplicationName = "IC-G18V";
    app.apiVersion = VK_API_VERSION_1_3;
    auto ici = mk<VkInstanceCreateInfo>(VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO);
    ici.pApplicationInfo = &app;
    VkInstance inst{};
    CHECK(vkCreateInstance(&ici, nullptr, &inst));

#define INST(fn) auto fn = reinterpret_cast<PFN_##fn>(gipa(inst, #fn)); require(fn != nullptr, #fn)
    INST(vkDestroyInstance);
    INST(vkEnumeratePhysicalDevices);
    INST(vkGetPhysicalDeviceProperties2);
    INST(vkGetPhysicalDeviceFeatures);
    INST(vkGetPhysicalDeviceQueueFamilyProperties);
    INST(vkGetPhysicalDeviceMemoryProperties);
    INST(vkCreateDevice);
    INST(vkGetDeviceProcAddr);

    uint32_t nphys = 1;
    VkPhysicalDevice phys{};
    CHECK(vkEnumeratePhysicalDevices(inst, &nphys, &phys));
    require(nphys == 1, "expected 1 physical device");
    auto dprop = mk<VkPhysicalDeviceDriverProperties>(VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES);
    auto p2 = mk<VkPhysicalDeviceProperties2>(VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2);
    p2.pNext = &dprop;
    vkGetPhysicalDeviceProperties2(phys, &p2);
    VkPhysicalDeviceFeatures sup{};
    vkGetPhysicalDeviceFeatures(phys, &sup);
    const auto& lim = p2.properties.limits;
    std::printf("drv=%s mode=%s rep=%u driverID=%u driver=%s info=%s device=%s api=0x%x ver=0x%x\n",
                drv.c_str(), mode.c_str(), rep, dprop.driverID, dprop.driverName, dprop.driverInfo,
                p2.properties.deviceName, p2.properties.apiVersion, p2.properties.driverVersion);
    std::printf("caps clip=%u cull=%u maxClip=%u maxCull=%u maxComb=%u fragAtomics=%u\n",
                sup.shaderClipDistance, sup.shaderCullDistance, lim.maxClipDistances,
                lim.maxCullDistances, lim.maxCombinedClipAndCullDistances, sup.fragmentStoresAndAtomics);

    if (drv == "S") {
        require(dprop.driverID == VK_DRIVER_ID_ARM_PROPRIETARY, "expected ARM stock driverID=9");
        require(!use_clip && !use_cull, "stock does not support clip/cull");
    } else if (drv == "P") {
        require(dprop.driverID == VK_DRIVER_ID_MESA_PANVK && std::strstr(dprop.driverInfo, "58f2c55854"),
                "expected PanVK G925 58f2c55854");
    } else if (drv == "F") {
        require(dprop.driverID == VK_DRIVER_ID_MESA_PANVK && std::strstr(dprop.driverInfo, "609e653f61"),
                "expected Faux123 609e653f61");
    }

    uint32_t qcount = 0;
    vkGetPhysicalDeviceQueueFamilyProperties(phys, &qcount, nullptr);
    std::vector<VkQueueFamilyProperties> qf(qcount);
    vkGetPhysicalDeviceQueueFamilyProperties(phys, &qcount, qf.data());
    uint32_t family = 0;
    while (family < qcount && !(qf[family].queueFlags & VK_QUEUE_GRAPHICS_BIT)) ++family;
    require(family < qcount, "no graphics queue");

    float prio = 1.0f;
    auto qci = mk<VkDeviceQueueCreateInfo>(VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO);
    qci.queueFamilyIndex = family;
    qci.queueCount = 1;
    qci.pQueuePriorities = &prio;

    VkPhysicalDeviceFeatures en{};
    if (has_fs) {
        require(sup.fragmentStoresAndAtomics, "fragmentStoresAndAtomics missing");
        en.fragmentStoresAndAtomics = VK_TRUE;
    }
    if (use_clip) {
        require(sup.shaderClipDistance && lim.maxClipDistances >= 1, "shaderClipDistance missing");
        en.shaderClipDistance = VK_TRUE;
    }
    if (use_cull) {
        require(sup.shaderCullDistance && lim.maxCullDistances >= 1, "shaderCullDistance missing");
        en.shaderCullDistance = VK_TRUE;
    }
    auto dci = mk<VkDeviceCreateInfo>(VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO);
    dci.queueCreateInfoCount = 1;
    dci.pQueueCreateInfos = &qci;
    dci.pEnabledFeatures = &en;
    VkDevice dev{};
    CHECK(vkCreateDevice(phys, &dci, nullptr, &dev));
    std::printf("vkCreateDevice=0 enabled clip=%u cull=%u fragAtomics=%u\n",
                en.shaderClipDistance, en.shaderCullDistance, en.fragmentStoresAndAtomics);

#define DEV(fn) auto fn = reinterpret_cast<PFN_##fn>(vkGetDeviceProcAddr(dev, #fn)); require(fn != nullptr, #fn)
    DEV(vkGetDeviceQueue); DEV(vkDestroyDevice);
    DEV(vkCreateImage); DEV(vkDestroyImage); DEV(vkGetImageMemoryRequirements); DEV(vkBindImageMemory);
    DEV(vkCreateImageView); DEV(vkDestroyImageView);
    DEV(vkCreateBuffer); DEV(vkDestroyBuffer); DEV(vkGetBufferMemoryRequirements); DEV(vkBindBufferMemory);
    DEV(vkAllocateMemory); DEV(vkFreeMemory); DEV(vkMapMemory); DEV(vkUnmapMemory);
    DEV(vkCreateRenderPass); DEV(vkDestroyRenderPass); DEV(vkCreateFramebuffer); DEV(vkDestroyFramebuffer);
    DEV(vkCreateDescriptorSetLayout); DEV(vkDestroyDescriptorSetLayout);
    DEV(vkCreateDescriptorPool); DEV(vkDestroyDescriptorPool); DEV(vkAllocateDescriptorSets);
    DEV(vkUpdateDescriptorSets); DEV(vkCmdBindDescriptorSets);
    DEV(vkCreatePipelineLayout); DEV(vkDestroyPipelineLayout);
    DEV(vkCreateShaderModule); DEV(vkDestroyShaderModule);
    DEV(vkCreateGraphicsPipelines); DEV(vkDestroyPipeline);
    DEV(vkCreateCommandPool); DEV(vkDestroyCommandPool); DEV(vkAllocateCommandBuffers); DEV(vkResetCommandBuffer);
    DEV(vkBeginCommandBuffer); DEV(vkEndCommandBuffer);
    DEV(vkCmdBeginRenderPass); DEV(vkCmdEndRenderPass); DEV(vkCmdBindPipeline); DEV(vkCmdBindVertexBuffers);
    DEV(vkCmdDraw); DEV(vkCmdPipelineBarrier); DEV(vkCmdCopyImageToBuffer);
    DEV(vkCreateFence); DEV(vkDestroyFence); DEV(vkWaitForFences); DEV(vkResetFences); DEV(vkQueueSubmit);

    VkQueue queue{};
    vkGetDeviceQueue(dev, family, 0, &queue);
    VkPhysicalDeviceMemoryProperties mp{};
    vkGetPhysicalDeviceMemoryProperties(phys, &mp);
    auto alloc_mem = [&](VkMemoryRequirements req, VkMemoryPropertyFlags flags) {
        uint32_t m = 0;
        while (m < mp.memoryTypeCount && (!(req.memoryTypeBits & (1u << m)) ||
               (mp.memoryTypes[m].propertyFlags & flags) != flags)) ++m;
        require(m < mp.memoryTypeCount, "no memory type");
        auto mai = mk<VkMemoryAllocateInfo>(VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO);
        mai.allocationSize = req.size;
        mai.memoryTypeIndex = m;
        VkDeviceMemory mem{};
        CHECK(vkAllocateMemory(dev, &mai, nullptr, &mem));
        return mem;
    };
    struct Buf { VkBuffer h; VkDeviceMemory m; void* p; };
    auto make_buf = [&](VkDeviceSize sz, VkBufferUsageFlags use) {
        auto bci = mk<VkBufferCreateInfo>(VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO);
        bci.size = sz; bci.usage = use; bci.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
        Buf b{};
        CHECK(vkCreateBuffer(dev, &bci, nullptr, &b.h));
        VkMemoryRequirements req{};
        vkGetBufferMemoryRequirements(dev, b.h, &req);
        b.m = alloc_mem(req, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
        CHECK(vkBindBufferMemory(dev, b.h, b.m, 0));
        CHECK(vkMapMemory(dev, b.m, 0, VK_WHOLE_SIZE, 0, &b.p));
        return b;
    };

    const auto vbuf = make_buf(6 * sizeof(Vertex), VK_BUFFER_USAGE_VERTEX_BUFFER_BIT);
    const auto cbuf = make_buf(2 * sizeof(uint32_t), VK_BUFFER_USAGE_STORAGE_BUFFER_BIT);
    const VkDeviceSize off_color = DEPTH_BYTES;
    const VkDeviceSize off_stencil = DEPTH_BYTES + COLOR_BYTES;
    const auto rbuf = make_buf(off_stencil + STENCIL_BYTES, VK_BUFFER_USAGE_TRANSFER_DST_BIT);

    auto ici_img = mk<VkImageCreateInfo>(VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO);
    ici_img.imageType = VK_IMAGE_TYPE_2D;
    ici_img.format = DEPTH_FMT;
    ici_img.extent = {SIZE, SIZE, 1};
    ici_img.mipLevels = ici_img.arrayLayers = 1;
    ici_img.samples = VK_SAMPLE_COUNT_1_BIT;
    ici_img.tiling = VK_IMAGE_TILING_OPTIMAL;
    ici_img.usage = VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
    ici_img.sharingMode = VK_SHARING_MODE_EXCLUSIVE;
    VkImage depth_img{};
    CHECK(vkCreateImage(dev, &ici_img, nullptr, &depth_img));
    VkMemoryRequirements dreq{};
    vkGetImageMemoryRequirements(dev, depth_img, &dreq);
    VkDeviceMemory depth_mem = alloc_mem(dreq, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    CHECK(vkBindImageMemory(dev, depth_img, depth_mem, 0));
    auto ivci = mk<VkImageViewCreateInfo>(VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO);
    ivci.image = depth_img; ivci.viewType = VK_IMAGE_VIEW_TYPE_2D; ivci.format = DEPTH_FMT;
    ivci.subresourceRange = {DS_ASPECT, 0, 1, 0, 1};
    VkImageView depth_view{};
    CHECK(vkCreateImageView(dev, &ivci, nullptr, &depth_view));

    VkImage color_img{}; VkDeviceMemory color_mem{}; VkImageView color_view{};
    if (has_fs) {
        auto cici = ici_img;
        cici.format = COLOR_FMT;
        cici.usage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
        CHECK(vkCreateImage(dev, &cici, nullptr, &color_img));
        VkMemoryRequirements creq{};
        vkGetImageMemoryRequirements(dev, color_img, &creq);
        color_mem = alloc_mem(creq, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
        CHECK(vkBindImageMemory(dev, color_img, color_mem, 0));
        auto civ = ivci;
        civ.image = color_img; civ.format = COLOR_FMT; civ.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
        CHECK(vkCreateImageView(dev, &civ, nullptr, &color_view));
    }

    const VkAttachmentDescription atts[2] = {
        {0, DEPTH_FMT, VK_SAMPLE_COUNT_1_BIT, VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_STORE_OP_STORE,
         VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_STORE_OP_STORE,
         VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL},
        {0, COLOR_FMT, VK_SAMPLE_COUNT_1_BIT, VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_STORE_OP_STORE,
         VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE,
         VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL}
    };
    const VkAttachmentReference dref{0, VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL};
    const VkAttachmentReference cref{1, VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL};
    VkSubpassDescription sp{};
    sp.pipelineBindPoint = VK_PIPELINE_BIND_POINT_GRAPHICS;
    sp.pDepthStencilAttachment = &dref;
    sp.colorAttachmentCount = has_fs ? 1 : 0;
    sp.pColorAttachments = has_fs ? &cref : nullptr;
    auto rpci = mk<VkRenderPassCreateInfo>(VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO);
    rpci.attachmentCount = has_fs ? 2 : 1; rpci.pAttachments = atts;
    rpci.subpassCount = 1; rpci.pSubpasses = &sp;
    VkRenderPass rp{};
    CHECK(vkCreateRenderPass(dev, &rpci, nullptr, &rp));

    VkImageView fviews[2] = {depth_view, color_view};
    auto fbci = mk<VkFramebufferCreateInfo>(VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO);
    fbci.renderPass = rp; fbci.attachmentCount = rpci.attachmentCount; fbci.pAttachments = fviews;
    fbci.width = fbci.height = SIZE; fbci.layers = 1;
    VkFramebuffer fb{};
    CHECK(vkCreateFramebuffer(dev, &fbci, nullptr, &fb));

    VkDescriptorSetLayout dsl{}; VkDescriptorPool dpool{}; VkDescriptorSet dset{};
    auto plci = mk<VkPipelineLayoutCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO);
    if (has_fs) {
        VkDescriptorSetLayoutBinding bnd{0, VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, 1, VK_SHADER_STAGE_FRAGMENT_BIT, nullptr};
        auto dslci = mk<VkDescriptorSetLayoutCreateInfo>(VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO);
        dslci.bindingCount = 1; dslci.pBindings = &bnd;
        CHECK(vkCreateDescriptorSetLayout(dev, &dslci, nullptr, &dsl));
        VkDescriptorPoolSize ps{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, 1};
        auto dpci = mk<VkDescriptorPoolCreateInfo>(VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO);
        dpci.maxSets = dpci.poolSizeCount = 1; dpci.pPoolSizes = &ps;
        CHECK(vkCreateDescriptorPool(dev, &dpci, nullptr, &dpool));
        auto dsai = mk<VkDescriptorSetAllocateInfo>(VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO);
        dsai.descriptorPool = dpool; dsai.descriptorSetCount = 1; dsai.pSetLayouts = &dsl;
        CHECK(vkAllocateDescriptorSets(dev, &dsai, &dset));
        VkDescriptorBufferInfo dbi{cbuf.h, 0, VK_WHOLE_SIZE};
        auto wds = mk<VkWriteDescriptorSet>(VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET);
        wds.dstSet = dset; wds.descriptorCount = 1;
        wds.descriptorType = VK_DESCRIPTOR_TYPE_STORAGE_BUFFER; wds.pBufferInfo = &dbi;
        vkUpdateDescriptorSets(dev, 1, &wds, 0, nullptr);
        plci.setLayoutCount = 1; plci.pSetLayouts = &dsl;
    }
    VkPipelineLayout playout{};
    CHECK(vkCreatePipelineLayout(dev, &plci, nullptr, &playout));

    auto make_mod = [&](const std::string& fn) {
        auto w = load_spv(in_dir + "/" + fn);
        auto smci = mk<VkShaderModuleCreateInfo>(VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO);
        smci.codeSize = w.size() * 4; smci.pCode = w.data();
        VkShaderModule m{};
        CHECK(vkCreateShaderModule(dev, &smci, nullptr, &m));
        return m;
    };

    VkPipelineShaderStageCreateInfo stages[2]{};
    stages[0] = mk<VkPipelineShaderStageCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO);
    stages[0].stage = VK_SHADER_STAGE_VERTEX_BIT;
    stages[0].module = make_mod(vs_name);
    stages[0].pName = "main";
    if (has_fs) {
        stages[1] = mk<VkPipelineShaderStageCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO);
        stages[1].stage = VK_SHADER_STAGE_FRAGMENT_BIT;
        stages[1].module = make_mod(fs_name);
        stages[1].pName = "main";
    }

    const VkVertexInputBindingDescription vbind{0, sizeof(Vertex), VK_VERTEX_INPUT_RATE_VERTEX};
    const VkVertexInputAttributeDescription vattr[2] = {
        {0, 0, VK_FORMAT_R32G32B32A32_SFLOAT, 0},
        {1, 0, VK_FORMAT_R32G32_SFLOAT, 16}
    };
    auto vin = mk<VkPipelineVertexInputStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO);
    vin.vertexBindingDescriptionCount = 1; vin.pVertexBindingDescriptions = &vbind;
    vin.vertexAttributeDescriptionCount = 2; vin.pVertexAttributeDescriptions = vattr;
    auto ia = mk<VkPipelineInputAssemblyStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO);
    ia.topology = VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST;
    const VkViewport vp{0, 0, SIZE, SIZE, 0, 1};
    const VkRect2D sc{{0, 0}, {SIZE, SIZE}};
    auto vps = mk<VkPipelineViewportStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO);
    vps.viewportCount = vps.scissorCount = 1; vps.pViewports = &vp; vps.pScissors = &sc;
    auto rs = mk<VkPipelineRasterizationStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO);
    rs.polygonMode = VK_POLYGON_MODE_FILL; rs.frontFace = VK_FRONT_FACE_COUNTER_CLOCKWISE; rs.lineWidth = 1.0f;
    auto ms = mk<VkPipelineMultisampleStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO);
    ms.rasterizationSamples = VK_SAMPLE_COUNT_1_BIT;
    auto ds = mk<VkPipelineDepthStencilStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO);
    ds.depthTestEnable = VK_TRUE; ds.depthWriteEnable = VK_TRUE; ds.depthCompareOp = VK_COMPARE_OP_GREATER_OR_EQUAL;
    ds.stencilTestEnable = VK_TRUE;
    ds.front = ds.back = {VK_STENCIL_OP_KEEP, VK_STENCIL_OP_REPLACE, VK_STENCIL_OP_KEEP,
                          VK_COMPARE_OP_ALWAYS, 0xff, 0xff, 1};
    VkPipelineColorBlendAttachmentState cba{};
    cba.colorWriteMask = VK_COLOR_COMPONENT_R_BIT | VK_COLOR_COMPONENT_G_BIT;
    auto cb_state = mk<VkPipelineColorBlendStateCreateInfo>(VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO);
    cb_state.attachmentCount = has_fs ? 1 : 0; cb_state.pAttachments = has_fs ? &cba : nullptr;

    auto gpci = mk<VkGraphicsPipelineCreateInfo>(VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO);
    gpci.stageCount = has_fs ? 2 : 1; gpci.pStages = stages;
    gpci.pVertexInputState = &vin; gpci.pInputAssemblyState = &ia;
    gpci.pViewportState = &vps; gpci.pRasterizationState = &rs;
    gpci.pMultisampleState = &ms; gpci.pDepthStencilState = &ds;
    gpci.pColorBlendState = &cb_state; gpci.layout = playout; gpci.renderPass = rp;
    VkPipeline pso{};
    CHECK(vkCreateGraphicsPipelines(dev, VK_NULL_HANDLE, 1, &gpci, nullptr, &pso));
    std::printf("vkCreateGraphicsPipelines=0 stages=%u vs=%s fs=%s\n", gpci.stageCount, vs_name.c_str(), fs_name.c_str());
    vkDestroyShaderModule(dev, stages[0].module, nullptr);
    if (has_fs) vkDestroyShaderModule(dev, stages[1].module, nullptr);

    auto cpci = mk<VkCommandPoolCreateInfo>(VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO);
    cpci.flags = VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT; cpci.queueFamilyIndex = family;
    VkCommandPool cpool{};
    CHECK(vkCreateCommandPool(dev, &cpci, nullptr, &cpool));
    auto cbai = mk<VkCommandBufferAllocateInfo>(VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO);
    cbai.commandPool = cpool; cbai.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY; cbai.commandBufferCount = 1;
    VkCommandBuffer cmd{};
    CHECK(vkAllocateCommandBuffers(dev, &cbai, &cmd));
    auto fci = mk<VkFenceCreateInfo>(VK_STRUCTURE_TYPE_FENCE_CREATE_INFO);
    VkFence fence{};
    CHECK(vkCreateFence(dev, &fci, nullptr, &fence));

    for (size_t i = 0; i < cases.size(); ++i) {
        std::memcpy(vbuf.p, cases[i].verts.data(), cases[i].verts.size() * sizeof(Vertex));
        std::memset(cbuf.p, 0, 2 * sizeof(uint32_t));
        CHECK(vkResetCommandBuffer(cmd, 0));
        auto cbbi = mk<VkCommandBufferBeginInfo>(VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO);
        cbbi.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
        CHECK(vkBeginCommandBuffer(cmd, &cbbi));

        VkClearValue cv[2]{};
        cv[0].depthStencil.depth = 0.0f; cv[0].depthStencil.stencil = 0;
        cv[1].color.float32[0] = -99.0f; cv[1].color.float32[1] = -99.0f;
        auto rpbi = mk<VkRenderPassBeginInfo>(VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO);
        rpbi.renderPass = rp; rpbi.framebuffer = fb; rpbi.renderArea = sc;
        rpbi.clearValueCount = rpci.attachmentCount; rpbi.pClearValues = cv;
        vkCmdBeginRenderPass(cmd, &rpbi, VK_SUBPASS_CONTENTS_INLINE);
        vkCmdBindPipeline(cmd, VK_PIPELINE_BIND_POINT_GRAPHICS, pso);
        if (has_fs) vkCmdBindDescriptorSets(cmd, VK_PIPELINE_BIND_POINT_GRAPHICS, playout, 0, 1, &dset, 0, nullptr);
        VkDeviceSize voff = 0;
        vkCmdBindVertexBuffers(cmd, 0, 1, &vbuf.h, &voff);
        vkCmdDraw(cmd, static_cast<uint32_t>(cases[i].verts.size()), 1, 0, 0);
        vkCmdEndRenderPass(cmd);

        auto db = mk<VkImageMemoryBarrier>(VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER);
        db.srcAccessMask = VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT;
        db.dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
        db.oldLayout = VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL;
        db.newLayout = VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
        db.srcQueueFamilyIndex = db.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        db.image = depth_img; db.subresourceRange = {DS_ASPECT, 0, 1, 0, 1};
        vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT | VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT,
                             VK_PIPELINE_STAGE_TRANSFER_BIT, 0, 0, nullptr, 0, nullptr, 1, &db);
        VkBufferImageCopy dcopy{0, 0, 0, {VK_IMAGE_ASPECT_DEPTH_BIT, 0, 0, 1}, {0, 0, 0}, {SIZE, SIZE, 1}};
        vkCmdCopyImageToBuffer(cmd, depth_img, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, rbuf.h, 1, &dcopy);
        VkBufferImageCopy scopy = dcopy;
        scopy.bufferOffset = off_stencil; scopy.imageSubresource.aspectMask = VK_IMAGE_ASPECT_STENCIL_BIT;
        vkCmdCopyImageToBuffer(cmd, depth_img, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, rbuf.h, 1, &scopy);

        if (has_fs) {
            auto cb = db;
            cb.srcAccessMask = VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT;
            cb.oldLayout = VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL;
            cb.image = color_img; cb.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
            vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
                                 0, 0, nullptr, 0, nullptr, 1, &cb);
            VkBufferImageCopy ccopy = dcopy;
            ccopy.bufferOffset = off_color; ccopy.imageSubresource.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
            vkCmdCopyImageToBuffer(cmd, color_img, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, rbuf.h, 1, &ccopy);
        }

        auto hb = mk<VkBufferMemoryBarrier>(VK_STRUCTURE_TYPE_BUFFER_MEMORY_BARRIER);
        hb.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT; hb.dstAccessMask = VK_ACCESS_HOST_READ_BIT;
        hb.srcQueueFamilyIndex = hb.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        hb.buffer = rbuf.h; hb.size = off_stencil + STENCIL_BYTES;
        vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_HOST_BIT,
                             0, 0, nullptr, 1, &hb, 0, nullptr);
        if (has_fs) {
            auto ab = hb;
            ab.srcAccessMask = VK_ACCESS_SHADER_WRITE_BIT; ab.buffer = cbuf.h; ab.size = 8;
            vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT, VK_PIPELINE_STAGE_HOST_BIT,
                                 0, 0, nullptr, 1, &ab, 0, nullptr);
        }
        CHECK(vkEndCommandBuffer(cmd));

        auto si = mk<VkSubmitInfo>(VK_STRUCTURE_TYPE_SUBMIT_INFO);
        si.commandBufferCount = 1; si.pCommandBuffers = &cmd;
        CHECK(vkResetFences(dev, 1, &fence));
        CHECK(vkQueueSubmit(queue, 1, &si, fence));
        CHECK(vkWaitForFences(dev, 1, &fence, VK_TRUE, 10'000'000'000ull));

        std::string prefix = out_dir + "/" + drv + "_" + mode + "_c" + std::to_string(i) + "_r" + std::to_string(rep);
        write_bin(prefix + ".d24", rbuf.p, DEPTH_BYTES);
        write_bin(prefix + ".s8", static_cast<const char*>(rbuf.p) + off_stencil, STENCIL_BYTES);
        if (has_fs) {
            write_bin(prefix + ".rg32f", static_cast<const char*>(rbuf.p) + off_color, COLOR_BYTES);
            write_bin(prefix + ".atomic", cbuf.p, 8);
        }
        const uint32_t* at = static_cast<const uint32_t*>(cbuf.p);
        std::printf("case=%zu atomics=%u,%u\n", i, has_fs ? at[0] : 0u, has_fs ? at[1] : 0u);
    }

    vkDestroyFence(dev, fence, nullptr);
    vkDestroyCommandPool(dev, cpool, nullptr);
    vkDestroyPipeline(dev, pso, nullptr);
    vkDestroyPipelineLayout(dev, playout, nullptr);
    if (has_fs) {
        vkDestroyDescriptorPool(dev, dpool, nullptr);
        vkDestroyDescriptorSetLayout(dev, dsl, nullptr);
    }
    vkDestroyFramebuffer(dev, fb, nullptr);
    vkDestroyRenderPass(dev, rp, nullptr);
    if (has_fs) {
        vkDestroyImageView(dev, color_view, nullptr);
        vkDestroyImage(dev, color_img, nullptr);
        vkFreeMemory(dev, color_mem, nullptr);
    }
    vkDestroyImageView(dev, depth_view, nullptr);
    vkDestroyImage(dev, depth_img, nullptr);
    vkFreeMemory(dev, depth_mem, nullptr);
    for (const auto& b : {vbuf, cbuf, rbuf}) {
        vkUnmapMemory(dev, b.m); vkDestroyBuffer(dev, b.h, nullptr); vkFreeMemory(dev, b.m, nullptr);
    }
    vkDestroyDevice(dev, nullptr);
    vkDestroyInstance(inst, nullptr);
    return 0;
}
