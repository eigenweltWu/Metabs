from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import numpy as np
import math
import boto3
import mimetypes
from botocore.client import Config
# =================  S3 配置 =================
# OSS_ENDPOINT_URL = "https://remotecst.s3.cn-east-1.qiniucs.com" 
OSS_ENDPOINT_URL = ""
OSS_ACCESS_KEY = ""
OSS_SECRET_KEY = ""
OSS_BUCKET_NAME = ""

# 初始化 S3 客户端
s3_client = boto3.client(
    's3',
    endpoint_url=OSS_ENDPOINT_URL,
    aws_access_key_id=OSS_ACCESS_KEY,
    aws_secret_access_key=OSS_SECRET_KEY,
    region_name='cn-east-1',
    config=Config(signature_version='s3v4', s3={'addressing_style': 'path'})
)
# ==================================================

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def clean_float(val):
    if isinstance(val, (list, np.ndarray)):
        return [clean_float(v) for v in val]
    if math.isnan(val) or math.isinf(val):
        return 0.0
    return float(val)

# ================= 新增：OSS 资源代理路由 =================
@app.get("/basemsapi/oss/{file_path:path}")
async def get_oss_file(file_path: str):
    """
    生成七牛云的临时预签名直链，并让浏览器重定向过去直接下载。
    """
    try:
        # 生成一个有效期为 3600 秒（1小时）的预签名 GET 请求 URL
        presigned_url = s3_client.generate_presigned_url(
            ClientMethod='get_object',
            Params={
                'Bucket': OSS_BUCKET_NAME,
                'Key': file_path
            },
            ExpiresIn=3600
        )
        
        # 直接返回 302 重定向，让浏览器去拉取七牛云的数据
        return RedirectResponse(url=presigned_url, status_code=302)
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
# =========================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=1602)