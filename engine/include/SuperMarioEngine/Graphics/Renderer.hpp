#pragma once

#include <memory>
#include <string>
#include <vector>
#include <glm/glm.hpp>

namespace SuperMarioEngine {

// 渲染器配置
struct RendererConfig {
    int windowWidth = 1280;
    int windowHeight = 720;
    bool vsync = true;
    bool fullscreen = false;
    int msaaSamples = 4;
    std::string windowTitle = "Super Mario: Pixel Revival";
};

// 顶点结构
struct Vertex {
    glm::vec3 position;
    glm::vec2 texCoord;
    glm::vec4 color;
    
    Vertex(const glm::vec3& pos = glm::vec3(0.0f),
           const glm::vec2& tex = glm::vec2(0.0f),
           const glm::vec4& col = glm::vec4(1.0f))
        : position(pos), texCoord(tex), color(col) {}
};

// 纹理格式
enum class TextureFormat {
    RGBA8,
    RGB8,
    RG8,
    R8,
    RGBA32F,
    Depth24Stencil8
};

// 纹理过滤模式
enum class TextureFilter {
    Nearest,
    Linear,
    NearestMipmapNearest,
    LinearMipmapNearest,
    NearestMipmapLinear,
    LinearMipmapLinear
};

// 纹理包装模式
enum class TextureWrap {
    Repeat,
    MirroredRepeat,
    ClampToEdge,
    ClampToBorder
};

// 混合模式
enum class BlendMode {
    None,
    Alpha,
    Additive,
    Multiply,
    Screen
};

// 2D精灵信息
struct SpriteInfo {
    glm::vec2 position = glm::vec2(0.0f);
    glm::vec2 size = glm::vec2(1.0f);
    glm::vec4 color = glm::vec4(1.0f);
    float rotation = 0.0f;
    glm::vec2 origin = glm::vec2(0.5f, 0.5f); // 中心点
    glm::vec4 texCoords = glm::vec4(0.0f, 0.0f, 1.0f, 1.0f); // u1, v1, u2, v2
    int layer = 0; // 渲染层（越大越靠前）
};

// 文本渲染信息
struct TextInfo {
    std::string text;
    glm::vec2 position = glm::vec2(0.0f);
    glm::vec4 color = glm::vec4(1.0f);
    float scale = 1.0f;
    int layer = 0;
};

/**
 * @brief 2D渲染器接口
 * 
 * 负责所有2D图形渲染，包括精灵、文本、基本几何图形等
 */
class Renderer {
public:
    virtual ~Renderer() = default;
    
    /**
     * @brief 初始化渲染器
     * @param config 渲染器配置
     * @return 初始化是否成功
     */
    virtual bool Initialize(const RendererConfig& config) = 0;
    
    /**
     * @brief 开始新的一帧渲染
     * @param clearColor 清除颜色（RGBA）
     */
    virtual void BeginFrame(const glm::vec4& clearColor = glm::vec4(0.0f, 0.0f, 0.0f, 1.0f)) = 0;
    
    /**
     * @brief 结束当前帧渲染并交换缓冲区
     */
    virtual void EndFrame() = 0;
    
    /**
     * @brief 关闭渲染器
     */
    virtual void Shutdown() = 0;
    
    /**
     * @brief 获取窗口宽度
     */
    virtual int GetWidth() const = 0;
    
    /**
     * @brief 获取窗口高度
     */
    virtual int GetHeight() const = 0;
    
    /**
     * @brief 获取宽高比
     */
    virtual float GetAspectRatio() const = 0;
    
    /**
     * @brief 设置视口
     * @param x 视口X坐标
     * @param y 视口Y坐标
     * @param width 视口宽度
     * @param height 视口高度
     */
    virtual void SetViewport(int x, int y, int width, int height) = 0;
    
    /**
     * @brief 设置投影矩阵（2D正交投影）
     * @param left 左边界
     * @param right 右边界
     * @param bottom 下边界
     * @param top 上边界
     * @param near 近平面
     * @param far 远平面
     */
    virtual void SetOrthographicProjection(float left, float right, 
                                          float bottom, float top,
                                          float near = -1.0f, float far = 1.0f) = 0;
    
    /**
     * @brief 设置相机位置（2D相机）
     * @param position 相机位置
     * @param zoom 缩放级别
     */
    virtual void SetCamera(const glm::vec2& position, float zoom = 1.0f) = 0;
    
    // 纹理操作
    /**
     * @brief 创建纹理
     * @param width 纹理宽度
     * @param height 纹理高度
     * @param format 纹理格式
     * @param data 纹理数据（可以为空）
     * @return 纹理ID
     */
    virtual unsigned int CreateTexture(int width, int height, 
                                      TextureFormat format = TextureFormat::RGBA8,
                                      const void* data = nullptr) = 0;
    
    /**
     * @brief 从文件加载纹理
     * @param filepath 纹理文件路径
     * @return 纹理ID，0表示失败
     */
    virtual unsigned int LoadTexture(const std::string& filepath) = 0;
    
    /**
     * @brief 设置纹理参数
     * @param textureId 纹理ID
     * @param filter 过滤模式
     * @param wrap 包装模式
     */
    virtual void SetTextureParameters(unsigned int textureId,
                                     TextureFilter filter = TextureFilter::Linear,
                                     TextureWrap wrap = TextureWrap::Repeat) = 0;
    
    /**
     * @brief 销毁纹理
     * @param textureId 纹理ID
     */
    virtual void DestroyTexture(unsigned int textureId) = 0;
    
    /**
     * @brief 绑定纹理
     * @param textureId 纹理ID
     * @param slot 纹理槽（0-31）
     */
    virtual void BindTexture(unsigned int textureId, int slot = 0) = 0;
    
    // 2D渲染命令
    /**
     * @brief 绘制精灵
     * @param sprite 精灵信息
     * @param textureId 纹理ID（0表示无纹理）
     */
    virtual void DrawSprite(const SpriteInfo& sprite, unsigned int textureId = 0) = 0;
    
    /**
     * @brief 绘制四边形
     * @param position 位置
     * @param size 大小
     * @param color 颜色
     * @param rotation 旋转角度（弧度）
     */
    virtual void DrawQuad(const glm::vec2& position, const glm::vec2& size,
                         const glm::vec4& color = glm::vec4(1.0f),
                         float rotation = 0.0f) = 0;
    
    /**
     * @brief 绘制矩形边框
     * @param position 位置
     * @param size 大小
     * @param color 颜色
     * @param thickness 边框厚度
     * @param rotation 旋转角度（弧度）
     */
    virtual void DrawRect(const glm::vec2& position, const glm::vec2& size,
                         const glm::vec4& color = glm::vec4(1.0f),
                         float thickness = 1.0f,
                         float rotation = 0.0f) = 0;
    
    /**
     * @brief 绘制圆形
     * @param center 圆心位置
     * @param radius 半径
     * @param color 颜色
     * @param segments 分段数（越高越圆滑）
     */
    virtual void DrawCircle(const glm::vec2& center, float radius,
                           const glm::vec4& color = glm::vec4(1.0f),
                           int segments = 32) = 0;
    
    /**
     * @brief 绘制线段
     * @param start 起点
     * @param end 终点
     * @param color 颜色
     * @param thickness 线宽
     */
    virtual void DrawLine(const glm::vec2& start, const glm::vec2& end,
                         const glm::vec4& color = glm::vec4(1.0f),
                         float thickness = 1.0f) = 0;
    
    /**
     * @brief 绘制文本
     * @param text 文本信息
     * @param fontTextureId 字体纹理ID
     */
    virtual void DrawText(const TextInfo& text, unsigned int fontTextureId) = 0;
    
    // 状态设置
    /**
     * @brief 设置混合模式
     * @param mode 混合模式
     */
    virtual void SetBlendMode(BlendMode mode) = 0;
    
    /**
     * @brief 设置裁剪矩形
     * @param x 裁剪区域X坐标
     * @param y 裁剪区域Y坐标
     * @param width 裁剪区域宽度
     * @param height 裁剪区域高度
     */
    virtual void SetScissor(int x, int y, int width, int height) = 0;
    
    /**
     * @brief 禁用裁剪
     */
    virtual void DisableScissor() = 0;
    
    // 统计信息
    /**
     * @brief 获取绘制调用次数
     */
    virtual int GetDrawCalls() const = 0;
    
    /**
     * @brief 获取顶点计数
     */
    virtual int GetVertexCount() const = 0;
    
    /**
     * @brief 重置统计信息
     */
    virtual void ResetStats() = 0;
    
    /**
     * @brief 获取渲染器名称
     */
    virtual std::string GetName() const = 0;
    
    /**
     * @brief 获取OpenGL版本信息
     */
    virtual std::string GetGLVersion() const = 0;
};

/**
 * @brief 创建OpenGL渲染器
 * @return 渲染器实例
 */
std::unique_ptr<Renderer> CreateOpenGLRenderer();

} // namespace SuperMarioEngine