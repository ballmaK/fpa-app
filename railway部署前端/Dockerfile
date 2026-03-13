FROM nginx:1.27-alpine

# 将打包好的前端静态资源拷贝到 Nginx 默认站点目录
COPY dist /usr/share/nginx/html

# 使用模板配置，支持 Railway 注入的 PORT 环境变量
COPY nginx.conf.template /etc/nginx/templates/default.conf.template

EXPOSE 8080

ENV PORT=8080

# 使用官方入口脚本，自动对 .template 做 envsubst，并以前台模式启动 Nginx
CMD ["/docker-entrypoint.sh", "nginx", "-g", "daemon off;"]

