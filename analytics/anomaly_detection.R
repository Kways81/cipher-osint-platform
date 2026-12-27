library(jsonlite)
library(igraph)

stdin_data <- paste(readLines(file("stdin", "r")), collapse = "")
input <- fromJSON(stdin_data)

if (length(input$entities) == 0) {
  cat(toJSON(list(), auto_unbox = TRUE), "\n")
  quit(status = 0)
}

entities <- as.data.frame(input$entities)
rels_raw <- input$relationships
relationships <- if (is.null(rels_raw) || length(rels_raw) == 0) {
  data.frame(entity_a = character(), entity_b = character(), strength = numeric(), stringsAsFactors = FALSE)
} else {
  as.data.frame(rels_raw)
}

anomalies <- list()

# --- Statistical pass: z-score on risk_score ---
if (nrow(entities) >= 3 && "risk_score" %in% colnames(entities)) {
  scores <- as.numeric(entities$risk_score)
  mean_risk <- mean(scores, na.rm = TRUE)
  sd_risk   <- sd(scores, na.rm = TRUE)

  if (!is.na(sd_risk) && sd_risk > 0) {
    for (i in seq_len(nrow(entities))) {
      if (is.na(scores[i])) next
      z <- (scores[i] - mean_risk) / sd_risk
      if (abs(z) > 2) {
        direction <- if (z > 0) "high" else "low"
        anomalies <- c(anomalies, list(list(
          entity_id = entities$id[i],
          type      = "statistical",
          severity  = "high",
          message   = paste0(
            entities$name[i], " has an unusually ", direction, " risk score (z=",
            round(z, 2), ", score=", round(scores[i], 2), ")"
          )
        )))
      }
    }
  }
}

# --- Structural pass: isolated and bridge nodes ---
if (nrow(relationships) > 0) {
  edges <- data.frame(
    from   = relationships$entity_a,
    to     = relationships$entity_b,
    weight = relationships$strength,
    stringsAsFactors = FALSE
  )
  g <- graph_from_data_frame(edges, directed = FALSE,
                              vertices = data.frame(name = entities$id, stringsAsFactors = FALSE))
  g <- simplify(g, remove.multiple = TRUE, remove.loops = TRUE)

  deg <- degree(g)
  btw <- betweenness(g, normalized = TRUE)

  # Bridge threshold: top 10% betweenness (only meaningful with enough nodes)
  btw_threshold <- if (length(btw) >= 10) quantile(btw, 0.9) else NA_real_

  for (i in seq_len(nrow(entities))) {
    eid   <- entities$id[i]
    ename <- entities$name[i]

    node_idx <- which(V(g)$name == eid)
    node_deg <- if (length(node_idx) > 0) as.integer(deg[node_idx]) else 0L

    if (node_deg == 0) {
      anomalies <- c(anomalies, list(list(
        entity_id = eid,
        type      = "structural",
        severity  = "medium",
        message   = paste0(ename, " is an isolated node with no connections")
      )))
    } else if (!is.na(btw_threshold) && !is.na(btw[[eid]]) && btw[[eid]] >= btw_threshold) {
      anomalies <- c(anomalies, list(list(
        entity_id = eid,
        type      = "structural",
        severity  = "medium",
        message   = paste0(ename, " is a high-betweenness bridge node (",
                           round(btw[[eid]] * 100, 1), "% betweenness)")
      )))
    }
  }
} else if (nrow(entities) > 1) {
  # No relationships: all nodes are isolated (skip when only 1 entity)
  for (i in seq_len(nrow(entities))) {
    anomalies <- c(anomalies, list(list(
      entity_id = entities$id[i],
      type      = "structural",
      severity  = "medium",
      message   = paste0(entities$name[i], " is an isolated node with no connections")
    )))
  }
}

cat(toJSON(anomalies, auto_unbox = TRUE), "\n")
