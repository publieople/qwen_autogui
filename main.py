import yaml
import sys
from agent import Agent


def load_config(config_path="config.yaml"):
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    config = load_config()
    
    print("=" * 60)
    print("电脑操作 Agent")
    print("=" * 60)
    print(f"API URL: {config['llm']['base_url']}")
    print(f"模型：{config['llm']['model']}")
    print("=" * 60)
    
    agent = Agent(config)
    
    try:
        if len(sys.argv) > 1:
            task = " ".join(sys.argv[1:])
        else:
            task = input("\n请输入任务：").strip()
        
        if not task:
            print("任务不能为空")
            return
        
        result = agent.run(task)
        
        print("\n" + "=" * 60)
        print("执行结果")
        print("=" * 60)
        print(f"成功：{result['success']}")
        print(f"结果：{result['result']}")
        print(f"迭代次数：{result['iterations']}")
        
    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"\n错误：{e}")
    finally:
        agent.close()


if __name__ == "__main__":
    main()
