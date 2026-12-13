"""Minimum spanning tree planning for undirected irrigation networks.
Weights represent user-supplied nonnegative pipe lengths or installation costs.
"""
import heapq
import math

def plan_network(nodes, edges):
    if not isinstance(nodes, list) or not 2 <= len(nodes) <= 200 or any(not isinstance(n, str) or not n.strip() or len(n)>80 for n in nodes) or len(set(nodes)) != len(nodes):
        raise ValueError("Provide 2–200 unique node names.")
    if not isinstance(edges,list) or len(edges)>20000:
        raise ValueError("Provide at most 20,000 edges.")
    adj={n:[] for n in nodes}
    validated=[]
    for edge in edges:
        if not isinstance(edge,dict):
            raise ValueError("Each edge must be an object.")
        u,v,w=edge.get("from"),edge.get("to"),edge.get("weight")
        if not isinstance(u,str) or not isinstance(v,str) or u not in adj or v not in adj or u==v or isinstance(w,bool) or not isinstance(w,(float,int)) or not math.isfinite(w) or w<0:
            raise ValueError("Invalid edge endpoints or weight.")
        validated.append((w,u,v))
        adj[u].append((w,u,v)); adj[v].append((w,v,u))
    visited={nodes[0]}; heap=adj[nodes[0]][:]; heapq.heapify(heap); prim=[]
    while heap and len(visited)<len(nodes):
        w,u,v=heapq.heappop(heap)
        if v in visited: continue
        visited.add(v); prim.append((w,u,v))
        for edge in adj[v]:
            if edge[2] not in visited: heapq.heappush(heap,edge)
    if len(visited)!=len(nodes): raise ValueError("Network is disconnected.")
    parent={n:n for n in nodes}
    def root(n):
        while parent[n]!=n:
            parent[n]=parent[parent[n]]; n=parent[n]
        return n
    kruskal=[]
    for w,u,v in sorted(validated):
        a,b=root(u),root(v)
        if a!=b:
            parent[a]=b; kruskal.append((w,u,v))
            if len(kruskal)==len(nodes)-1: break
    def result(tree):
        return {"edges":[{"from":u,"to":v,"weight":w} for w,u,v in tree],"total_weight":math.fsum(w for w,_,_ in tree)}
    return {"prim":result(prim),"kruskal":result(kruskal),"note":"Minimizes supplied edge weights; hydraulic feasibility and actual water savings require separate validation."}
