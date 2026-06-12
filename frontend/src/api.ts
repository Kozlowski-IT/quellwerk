export interface SearchHit {
  document: string;
  title: string;
  section: string;
  text: string;
  score: number;
}

export interface Answer {
  text: string;
  source_indexes: number[];
}

export interface SearchResult {
  query: string;
  hits: SearchHit[];
  answer: Answer | null;
}

export interface DocumentInfo {
  document: string;
  title: string;
  sections: number;
}

export async function search(query: string): Promise<SearchResult> {
  const response = await fetch('/api/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }),
  });
  if (!response.ok) {
    throw new Error(response.status === 429 ? 'rate-limit' : 'server');
  }
  return response.json() as Promise<SearchResult>;
}

export async function listDocuments(): Promise<DocumentInfo[]> {
  const response = await fetch('/api/documents');
  if (!response.ok) throw new Error('server');
  return response.json() as Promise<DocumentInfo[]>;
}
