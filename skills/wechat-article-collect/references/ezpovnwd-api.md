# ezpovnwd API 完整参考

## 基础信息

- **域名**: ezpovnwd.sealoshzh.site
- **协议**: HTTPS
- **认证方式**: 查询参数 `k={token}`, 当前token为 `EwV2nQ3zIB`

## 端点列表

### 订阅管理

#### 获取订阅列表
```
GET /list?k=EwV2nQ3zIB
```
返回当前所有已订阅的公众号列表。

响应示例:
```json
{
  "data": [
    {
      "id": 3072107639,
      "name": "最高人民法院",
      "link": "https://ezpovnwd.sealoshzh.site/feed/3072107639.xml",
      "paused": false,
      "check_time": "2026-07-08T09:50:48.349001742+08:00",
      "next_update_time": "2026-07-08T20:04:41.491858884+08:00"
    }
  ],
  "err": "",
  "meta": {"total": 2}
}
```

#### 订阅新公众号(通过文章链接)
```
GET /addurl?k=EwV2nQ3zIB&url=https://mp.weixin.qq.com/s/{short_id}
```
通过微信文章短链接自动提取公众号信息并订阅。推荐使用方式。

#### 订阅新公众号(通过ID)
```
GET /add/{biz_id}?k=EwV2nQ3zIB
```

#### 暂停/恢复订阅
```
GET /pause/{biz_id}?k=EwV2nQ3zIB&status=true
```
status=true=暂停, status=false=恢复

### 数据获取

#### 查询文章
```
GET /api/query?k=EwV2nQ3zIB&bid={biz_id}&after={YYYYMMDD}
```
查询指定公众号在指定日期之后的文章。

响应字段:
| 字段 | 说明 |
|------|------|
| biz_id | 公众号数字ID |
| biz_name | 公众号名称 |
| title | 文章标题 |
| desc | 文章描述/摘要 |
| created | 发布时间 (ISO格式含时区) |
| link | 文章链接 |
| content | 文章HTML内容 |

### 系统

#### 获取配置
```
GET /config?k=EwV2nQ3zIB
```

## biz_id 与 __biz 的关系

```
__biz = base64( String(biz_id) )
biz_id = int( atob(__biz) )

示例:
biz_id = 3072107639
__biz = "MzA3MjEwNzYzOQ=="
```

## 注意

- 所有端点均使用GET方法
- token通过URL参数k传递
- 订阅数据缓存在服务端,check_time和next_update_time指示下次更新时机
- /api/query 返回的文章数据不含阅读量/点赞等统计数据
- /s/短链接形式的微信文章URL可直接用于/addurl接口<｜end▁of▁thinking｜>
