from pydantic import BaseModel, Field

from casepilot.llm import LLM, dump_json
from casepilot.models import CoverageItem, Feature


class DomainEnhanceResult(BaseModel):
    domain_coverage_items: list[CoverageItem] = Field(default_factory=list)


SYSTEM = """你是语聊房领域测试专家。你的任务是补充领域覆盖项，不写完整用例。
语聊房常见维度：
1. 房间状态：未开播、进行中、已结束、封禁、满员。
2. 用户角色：房主、管理员、麦上用户、麦下用户、普通观众、游客、黑名单用户。
3. 麦位：上麦、下麦、抱麦、锁麦、禁麦、开麦、关麦、麦位满员。
4. 音频：静音、耳返、蓝牙耳机、切后台、来电打断、麦克风权限。
5. 互动：发消息、送礼、点赞、关注、邀请、踢人、举报。
6. 网络：弱网、断网重连、切换 Wi-Fi/蜂窝网络、接口超时。
硬规则：
1. 只补和功能点相关的覆盖项。
2. 不要补无关场景。
3. source 必须是 领域扩展 或 待确认。
4. coverage_id 使用 D001、D002。
"""


def enhance_domain(
    llm: LLM,
    features: list[Feature],
    coverage_items: list[CoverageItem],
) -> list[CoverageItem]:
    user = (
        "请基于功能点和基础覆盖项，补充语聊房领域覆盖项：\n\n"
        f"功能点：{dump_json(features)}\n\n基础覆盖项：{dump_json(coverage_items)}"
    )
    return llm.complete_json(SYSTEM, user, DomainEnhanceResult).domain_coverage_items

