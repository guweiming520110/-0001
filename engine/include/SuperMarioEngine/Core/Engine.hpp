#pragma once

#include <string>
#include <memory>
#include <functional>

namespace SuperMarioEngine {

// 引擎配置结构体
struct EngineConfig {
    std::string windowTitle = "Super Mario: Pixel Revival";
    int windowWidth = 1280;
    int windowHeight = 720;
    bool fullscreen = false;
    bool vsync = true;
    int targetFPS = 60;
    std::string assetsPath = "assets/";
    std::string logsPath = "logs/";
};

// 引擎状态枚举
enum class EngineState {
    Uninitialized,
    Initializing,
    Running,
    Paused,
    ShuttingDown,
    Terminated
};

// 引擎事件回调
struct EngineCallbacks {
    std::function<void()> onInitialize;
    std::function<void(float deltaTime)> onUpdate;
    std::function<void(float deltaTime)> onRender;
    std::function<void()> onShutdown;
    std::function<void(const std::string&)> onError;
};

/**
 * @brief 超级玛丽游戏引擎主类
 * 
 * 负责管理游戏生命周期、资源加载、系统初始化和主循环
 */
class Engine {
public:
    /**
     * @brief 构造函数
     * @param config 引擎配置
     */
    explicit Engine(const EngineConfig& config = EngineConfig());
    
    /**
     * @brief 析构函数
     */
    ~Engine();
    
    // 禁用拷贝和移动
    Engine(const Engine&) = delete;
    Engine& operator=(const Engine&) = delete;
    Engine(Engine&&) = delete;
    Engine& operator=(Engine&&) = delete;
    
    /**
     * @brief 初始化引擎
     * @param callbacks 引擎回调函数
     * @return 初始化是否成功
     */
    bool Initialize(const EngineCallbacks& callbacks);
    
    /**
     * @brief 运行引擎主循环
     */
    void Run();
    
    /**
     * @brief 暂停引擎
     */
    void Pause();
    
    /**
     * @brief 恢复引擎运行
     */
    void Resume();
    
    /**
     * @brief 请求关闭引擎
     */
    void RequestShutdown();
    
    /**
     * @brief 获取引擎状态
     * @return 当前引擎状态
     */
    EngineState GetState() const;
    
    /**
     * @brief 获取帧时间（秒）
     * @return 上一帧的持续时间
     */
    float GetDeltaTime() const;
    
    /**
     * @brief 获取总运行时间（秒）
     * @return 引擎运行的总时间
     */
    float GetTotalTime() const;
    
    /**
     * @brief 获取FPS
     * @return 当前帧率
     */
    int GetFPS() const;
    
    /**
     * @brief 获取配置
     * @return 引擎配置引用
     */
    const EngineConfig& GetConfig() const;
    
    /**
     * @brief 获取窗口宽度
     * @return 窗口宽度
     */
    int GetWindowWidth() const;
    
    /**
     * @brief 获取窗口高度
     * @return 窗口高度
     */
    int GetWindowHeight() const;
    
    /**
     * @brief 检查引擎是否正在运行
     * @return 是否正在运行
     */
    bool IsRunning() const;
    
    /**
     * @brief 检查引擎是否已暂停
     * @return 是否已暂停
     */
    bool IsPaused() const;

private:
    // 私有实现类
    class Impl;
    std::unique_ptr<Impl> m_impl;
};

} // namespace SuperMarioEngine