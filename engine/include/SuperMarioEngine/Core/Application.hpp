#pragma once

#include "Engine.hpp"
#include <memory>

namespace SuperMarioEngine {

/**
 * @brief 应用程序基类
 * 
 * 所有游戏应用都应该继承此类并实现虚函数
 */
class Application {
public:
    /**
     * @brief 构造函数
     * @param config 引擎配置
     */
    explicit Application(const EngineConfig& config = EngineConfig());
    
    /**
     * @brief 虚析构函数
     */
    virtual ~Application();
    
    /**
     * @brief 运行应用程序
     * @return 应用程序退出码
     */
    int Run();
    
    /**
     * @brief 获取引擎实例
     * @return 引擎引用
     */
    Engine& GetEngine();
    
    /**
     * @brief 获取引擎实例（const版本）
     * @return 引擎常量引用
     */
    const Engine& GetEngine() const;

protected:
    /**
     * @brief 应用程序初始化（由子类实现）
     * @return 初始化是否成功
     */
    virtual bool OnInitialize() = 0;
    
    /**
     * @brief 应用程序更新（由子类实现）
     * @param deltaTime 帧时间（秒）
     */
    virtual void OnUpdate(float deltaTime) = 0;
    
    /**
     * @brief 应用程序渲染（由子类实现）
     * @param deltaTime 帧时间（秒）
     */
    virtual void OnRender(float deltaTime) = 0;
    
    /**
     * @brief 应用程序关闭（由子类实现）
     */
    virtual void OnShutdown() = 0;
    
    /**
     * @brief 错误处理（由子类实现）
     * @param error 错误信息
     */
    virtual void OnError(const std::string& error) = 0;
    
    /**
     * @brief 获取应用程序名称
     * @return 应用程序名称
     */
    virtual std::string GetAppName() const = 0;
    
    /**
     * @brief 获取应用程序版本
     * @return 应用程序版本字符串
     */
    virtual std::string GetAppVersion() const = 0;

private:
    // 引擎回调包装函数
    bool InitializeCallback();
    void UpdateCallback(float deltaTime);
    void RenderCallback(float deltaTime);
    void ShutdownCallback();
    void ErrorCallback(const std::string& error);
    
    std::unique_ptr<Engine> m_engine;
    EngineConfig m_config;
};

} // namespace SuperMarioEngine