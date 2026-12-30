# syntax=docker/dockerfile:1
# ============================================================================
# llok-api Dockerfile — 1P-02(Go API 골격·CI·Docker/Watchtower 배포)
#
# 멀티스테이지 빌드:
#   1) build — golang 이미지로 llok-api 정적 바이너리 컴파일(CGO_ENABLED=0)
#   2) runtime — distroless nonroot 최소 이미지로 바이너리만 복사
#
# 특징:
#   - 최종 이미지에 컴파일러·소스 없음(작고 안전)
#   - nonroot(uid 65532) 실행 — 권한 최소화
#   - PORT(기본 3000) 리스닝 — compose에서 호스트 포트로 매핑
#
# 빌드(저장소 루트에서): docker build -t llok-api .
# 비밀값은 이 파일에 NEVER 포함 — 런타임 환경변수로만 주입(compose/.env).
# ============================================================================

# --------------------------------------------------------------------------
# Stage 1: build
# --------------------------------------------------------------------------
FROM golang:1.27 AS build

WORKDIR /src

# 의존성 캐싱: go.mod/go.sum만 먼저 복사해 의존성을 다운로드(소스 변경 시 재사용)
COPY server/go.mod server/go.sum ./
RUN go mod download

# 소스 복사 후 정적 바이너리 빌드
COPY server/ ./
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w" \
    -o /out/llok-api ./cmd/llok-api

# --------------------------------------------------------------------------
# Stage 2: runtime (distroless nonroot)
# --------------------------------------------------------------------------
FROM gcr.io/distroless/base-debian12:nonroot

WORKDIR /

# 빌드 스테이지에서 바이너리만 복사
COPY --from=build /out/llok-api /llok-api

# 컨테이너 기본 포트 — compose/런타임에서 PORT로 오버라이드 가능
ENV PORT=3000
EXPOSE 3000

# nonroot(uid 65532)로 실행 — distroless nonroot 이미지와 동일 uid
USER 65532

ENTRYPOINT ["/llok-api"]