import { useEffect, useRef } from 'react'
import * as d3 from 'd3'
import { colors } from '../theme/colors'
import type { EntityOut, RelationshipOut } from '../types'

interface GraphNode extends d3.SimulationNodeDatum {
  id: string
  name: string
  type: string
  risk_score: number
}

interface GraphLink extends d3.SimulationLinkDatum<GraphNode> {
  id: string
  relationship_type: string
  strength: number
}

interface Props {
  entities: EntityOut[]
  relationships: RelationshipOut[]
  onNodeSelect: (entity: EntityOut | null) => void
  selectedEntityId: string | null
}

function riskColor(score: number): string {
  if (score < 0.4) return colors.green
  if (score < 0.7) return colors.amber
  return colors.red
}

export default function GraphCanvas({ entities, relationships, onNodeSelect, selectedEntityId }: Props) {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    d3.select(container).selectAll('*').remove()
    if (entities.length === 0) return

    const width = container.clientWidth
    const height = container.clientHeight

    const nodes: GraphNode[] = entities.map(e => ({
      id: e.id,
      name: e.name,
      type: e.type,
      risk_score: e.risk_score,
    }))

    const nodeById = new Map(nodes.map(n => [n.id, n]))

    const links: GraphLink[] = relationships
      .filter(r => nodeById.has(r.entity_a) && nodeById.has(r.entity_b))
      .map(r => ({
        id: r.id,
        source: r.entity_a,
        target: r.entity_b,
        relationship_type: r.relationship_type,
        strength: r.strength,
      }))

    const svg = d3
      .select(container)
      .append('svg')
      .attr('width', width)
      .attr('height', height)
      .style('background', colors.navy)

    const g = svg.append('g')

    svg.call(
      d3.zoom<SVGSVGElement, unknown>()
        .scaleExtent([0.2, 4])
        .on('zoom', event => g.attr('transform', event.transform as string)),
    )

    svg.on('click', () => onNodeSelect(null))

    const simulation = d3
      .forceSimulation(nodes)
      .force('link', d3.forceLink<GraphNode, GraphLink>(links).id(d => d.id).distance(120))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))

    const linkEls = g
      .append('g')
      .selectAll('line')
      .data(links)
      .join('line')
      .attr('stroke', colors.border)
      .attr('stroke-opacity', d => 0.3 + d.strength * 0.7)
      .attr('stroke-width', 1.5)

    const nodeGroups = g
      .append('g')
      .selectAll<SVGGElement, GraphNode>('g')
      .data(nodes)
      .join('g')
      .style('cursor', 'pointer')
      .call(
        d3
          .drag<SVGGElement, GraphNode>()
          .on('start', (event, d) => {
            if (!event.active) simulation.alphaTarget(0.3).restart()
            d.fx = d.x
            d.fy = d.y
          })
          .on('drag', (event, d) => {
            d.fx = event.x
            d.fy = event.y
          })
          .on('end', (event, d) => {
            if (!event.active) simulation.alphaTarget(0)
            d.fx = null
            d.fy = null
          }),
      )
      .on('click', (event, d) => {
        event.stopPropagation()
        const entity = entities.find(e => e.id === d.id) ?? null
        onNodeSelect(entity)
      })

    nodeGroups
      .append('circle')
      .attr('r', 14)
      .attr('fill', d => riskColor(d.risk_score))
      .attr('stroke', d => (d.id === selectedEntityId ? colors.amber : colors.border))
      .attr('stroke-width', d => (d.id === selectedEntityId ? 3 : 1.5))

    nodeGroups
      .append('text')
      .text(d => d.name)
      .attr('text-anchor', 'middle')
      .attr('dy', 26)
      .attr('fill', colors.secondary)
      .attr('font-size', 11)
      .attr('font-family', 'monospace')
      .style('pointer-events', 'none')

    simulation.on('tick', () => {
      linkEls
        .attr('x1', d => (d.source as GraphNode).x ?? 0)
        .attr('y1', d => (d.source as GraphNode).y ?? 0)
        .attr('x2', d => (d.target as GraphNode).x ?? 0)
        .attr('y2', d => (d.target as GraphNode).y ?? 0)

      nodeGroups.attr('transform', d => `translate(${d.x ?? 0},${d.y ?? 0})`)
    })

    return () => {
      simulation.stop()
    }
  }, [entities, relationships, selectedEntityId, onNodeSelect])

  return <div ref={containerRef} className="w-full h-full" />
}
