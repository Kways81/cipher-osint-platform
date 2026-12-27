library(jsonlite)

stdin_data <- paste(readLines(file("stdin", "r")), collapse = "")
input <- fromJSON(stdin_data)

if (length(input$entities) == 0) {
  cat(toJSON(list(), auto_unbox = TRUE))
  quit(status = 0)
}

entities <- as.data.frame(input$entities)
relationships <- as.data.frame(input$relationships)

type_weights <- c(person = 1.0, organisation = 0.8, location = 0.5,
                  vehicle = 0.6, asset = 0.6, event = 0.5)

# Pre-compute per-entity relationship counts once (avoids O(N²) inside score_entity)
if (nrow(relationships) > 0) {
  degree <- sapply(entities$id, function(x) {
    nrow(relationships[relationships$entity_a == x | relationships$entity_b == x, ])
  })
  names(degree) <- entities$id
  max_degree <- max(degree, na.rm = TRUE)
} else {
  degree <- setNames(rep(0L, nrow(entities)), entities$id)
  max_degree <- 0
}

score_entity <- function(eid) {
  row <- entities[entities$id == eid, ]
  etype <- row$type

  # Safe type weight lookup: single bracket returns NA for missing keys
  tw <- type_weights[etype]
  type_w <- if (!is.na(tw)) as.numeric(tw) else 0.5

  # Relationship score (uses pre-computed degree)
  rel_count <- degree[[eid]]
  if (max_degree > 0 && rel_count > 0) {
    rel_rows <- relationships[relationships$entity_a == eid | relationships$entity_b == eid, ]
    rel_score <- (rel_count / max_degree) * mean(rel_rows$strength)
  } else {
    rel_score <- 0
  }

  # OSINT score
  osint_score <- min(row$osint_count / 10, 1.0)

  # Weighted composite, clamped and rounded
  raw <- (type_w * 0.3) + (rel_score * 0.4) + (osint_score * 0.3)
  round(min(max(raw, 0.0), 1.0), 4)
}

results <- lapply(entities$id, function(eid) {
  list(entity_id = eid, risk_score = score_entity(eid))
})

cat(toJSON(results, auto_unbox = TRUE))
