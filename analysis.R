# StudySpot Finder：R 統計分析與推薦模型檢核
# 執行方式：在專案根目錄執行 source("analysis.R")

required_packages <- c("readr", "dplyr", "ggplot2")
missing <- required_packages[!vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing) > 0) {
  stop("請先安裝套件：", paste(missing, collapse = ", "))
}

library(readr)
library(dplyr)
library(ggplot2)

set.seed(20261220)
spots <- read_csv("data/study_spots.csv", show_col_types = FALSE)

required_cols <- c("name", "area", "price_min", "price_max",
                   "quiet", "lighting", "comfort", "wifi", "outlet", "discussion")
stopifnot(all(required_cols %in% names(spots)))
stopifnot(!anyDuplicated(spots$name))
stopifnot(all(spots$price_min >= 0), all(spots$price_max >= spots$price_min))

# 描述統計：各區域地點數與價格概況
summary_table <- spots %>%
  group_by(area) %>%
  summarise(
    n = n(),
    mean_min_price = mean(price_min),
    median_min_price = median(price_min),
    .groups = "drop"
  )
print(summary_table)
write_csv(summary_table, "data/area_summary.csv")

# 比較基準：等權重推薦 vs. 使用者偏好權重
# 以「安靜專心」為示範情境
target <- c(quiet = 5, lighting = 3, comfort = 3, discussion = 1)
features <- names(target)

score_data <- spots
for (v in features) {
  score_data[[paste0(v, "_match")]] <- 1 - abs(score_data[[v]] - target[[v]]) / 5
}

match_cols <- paste0(features, "_match")
score_data <- score_data %>%
  mutate(
    equal_weight_score = rowMeans(across(all_of(match_cols))) * 100,
    quiet_priority_score = (
      quiet_match * 0.55 + lighting_match * 0.15 +
      comfort_match * 0.15 + discussion_match * 0.15
    ) * 100
  )

comparison <- score_data %>%
  select(name, equal_weight_score, quiet_priority_score) %>%
  arrange(desc(quiet_priority_score))
print(comparison)
write_csv(comparison, "data/score_comparison.csv")

p <- ggplot(comparison, aes(x = reorder(name, quiet_priority_score),
                            y = quiet_priority_score)) +
  geom_col() +
  coord_flip() +
  labs(title = "安靜專心情境：地點適合度排序",
       x = "示範地點", y = "適合度分數（0–100）") +
  theme_minimal()
ggsave("data/recommendation_plot.png", p, width = 8, height = 5, dpi = 150)

# 權重敏感度模擬：隨機產生 1,000 組非負權重，觀察每個地點成為第一名的比例
B <- 1000
wins <- setNames(rep(0, nrow(score_data)), score_data$name)
for (b in seq_len(B)) {
  w <- rexp(length(features))
  names(w) <- features
  s <- as.matrix(score_data[, match_cols])
  weighted <- as.numeric(s %*% (w / sum(w)))
  winner <- which.max(weighted)
  wins[winner] <- wins[winner] + 1
}
robustness <- tibble(
  name = names(wins),
  top_rank_rate = as.numeric(wins) / B
) %>% arrange(desc(top_rank_rate))
print(robustness)
write_csv(robustness, "data/weight_sensitivity.csv")

cat("\\n注意：目前 CSV 是合成示範資料，分析結果不能解讀為真實店家結論。\\n")
cat("R version：", R.version.string, "\\n")
print(sessionInfo())
