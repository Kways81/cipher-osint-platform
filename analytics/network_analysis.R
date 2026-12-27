library(jsonlite)
library(igraph)

stdin_data <- paste(readLines(file("stdin", "r")), collapse = "")
input <- fromJSON(stdin_data)

if (length(input$entities) == 0) {
  cat(toJSON(list(centrality = list(), paths = list()), auto_unbox = TRUE), "\n")
  quit(status = 0)
}

entities <- as.data.frame(input$entities)
rels_raw <- input$relationships
relationships <- if (is.null(rels_raw) || length(rels_raw) == 0) {
  data.frame(entity_a = character(), entity_b = character(), strength = numeric(), stringsAsFactors = FALSE)
} else {
  as.data.frame(rels_raw)
}

empty_centrality <- function() {
  lapply(entities$id, function(eid) {
    list(entity_id = eid, degree = 0L, betweenness = 0.0, community = 1L)
  })
}

if (nrow(relationships) == 0) {
  cat(toJSON(list(centrality = empty_centrality(), paths = list()), auto_unbox = TRUE), "\n")
  quit(status = 0)
}

edges <- data.frame(
  from   = relationships$entity_a,
  to     = relationships$entity_b,
  weight = relationships$strength,
  stringsAsFactors = FALSE
)
g <- graph_from_data_frame(edges, directed = FALSE,
                           vertices = data.frame(name = entities$id, stringsAsFactors = FALSE))
g <- simplify(g, remove.multiple = TRUE, remove.loops = TRUE)

deg <- degree(g, normalized = FALSE)
btw <- betweenness(g, normalized = TRUE)
comm <- cluster_louvain(g)

centrality <- lapply(entities$id, function(eid) {
  list(
    entity_id   = eid,
    degree      = as.integer(deg[[eid]]),
    betweenness = round(as.numeric(btw[[eid]]), 4),
    community   = as.integer(membership(comm)[[eid]])
  )
})

paths_list <- list()
if (nrow(entities) >= 2 && "risk_score" %in% colnames(entities)) {
  scored_entities <- entities[!is.na(entities$risk_score), ]
  sorted <- scored_entities[order(-scored_entities$risk_score), ]
  top2 <- head(sorted$id, 2)
  if (length(top2) == 2 && top2[1] != top2[2]) {
    sp <- tryCatch(
      shortest_paths(g, from = top2[1], to = top2[2])$vpath[[1]],
      error = function(e) {
        message("shortest_paths error: ", conditionMessage(e))
        integer(0)
      }
    )
    if (length(sp) > 0) {
      paths_list <- list(list(
        from = top2[1],
        to   = top2[2],
        path = as.character(V(g)$name[sp])
      ))
    }
  }
}

cat(toJSON(list(centrality = centrality, paths = paths_list), auto_unbox = TRUE), "\n")
