"""
Knowledge Base Builder

Builds searchable FAISS index from knowledge sources:
- University program data (data/programs.csv)
- Graduate admissions data (WebScraped_data/csv/Processed_data.csv) 
- FAQ documents (docs/faq.csv)

Usage:
    # Build index with OpenAI embeddings (if OPENAI_API_KEY set)
    python backend/chatbot/knowledge_builder.py --build
    
    # Force local embeddings (sentence-transformers)
    python backend/chatbot/knowledge_builder.py --build --force-local
    
    # Rebuild from scratch
    python backend/chatbot/knowledge_builder.py --rebuild
    
Output:
    - backend/chatbot/index/faiss.index
    - backend/chatbot/index/metadata.json
"""

import argparse
import csv
import json
import logging
import sys
from pathlib import Path
from typing import List, Dict, Any
import time

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
PROGRAMS_CSV = PROJECT_ROOT / "data" / "programs.csv"
GRAD_DATA_CSV = PROJECT_ROOT / "WebScraped_data" / "csv" / "Processed_data.csv"
FAQ_CSV = PROJECT_ROOT / "docs" / "faq.csv"
INDEX_DIR = Path(__file__).parent / "index"
FAISS_INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.json"


def load_programs_data() -> List[Dict[str, Any]]:
    """Load university programs from CSV."""
    documents = []
    
    if not PROGRAMS_CSV.exists():
        logger.warning(f"⚠️ Programs CSV not found: {PROGRAMS_CSV}")
        return documents
    
    try:
        with open(PROGRAMS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Build rich text description
                text_parts = []
                
                university = row.get('university_name', '').strip()
                program = row.get('program_name', '').strip()
                country = row.get('country', '').strip()
                description = row.get('description', '').strip()
                
                if university:
                    text_parts.append(f"University: {university}")
                if program:
                    text_parts.append(f"Program: {program}")
                if country:
                    text_parts.append(f"Country: {country}")
                if description:
                    text_parts.append(f"Description: {description}")
                
                # Add requirements if available
                if 'median_gpa' in row and row['median_gpa']:
                    text_parts.append(f"Median GPA: {row['median_gpa']}")
                if 'median_gre' in row and row['median_gre']:
                    text_parts.append(f"Median GRE: {row['median_gre']}")
                if 'tuition_usd' in row and row['tuition_usd']:
                    text_parts.append(f"Tuition: ${row['tuition_usd']}")
                
                text = ". ".join(text_parts)
                
                if len(text) < 20:  # Skip invalid entries
                    continue
                
                doc = {
                    "id": row.get('program_id', f"prog_{len(documents)}"),
                    "text": text,
                    "source": f"Program: {university} - {program}",
                    "source_type": "program",
                    "university": university,
                    "program": program,
                    "country": country,
                    "url": row.get('url', ''),
                    "program_id": row.get('program_id', '')
                }
                
                documents.append(doc)
        
        logger.info(f"✅ Loaded {len(documents)} program documents")
        
    except Exception as e:
        logger.error(f"❌ Error loading programs: {e}")
    
    return documents


def load_graduate_data() -> List[Dict[str, Any]]:
    """Load graduate admissions statistics."""
    documents = []
    
    if not GRAD_DATA_CSV.exists():
        logger.warning(f"⚠️ Graduate data CSV not found: {GRAD_DATA_CSV}")
        return documents
    
    try:
        # Group by university for aggregation
        university_stats = {}
        
        with open(GRAD_DATA_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                univ = row.get('univName', '').strip().strip('"')
                if not univ:
                    continue
                
                if univ not in university_stats:
                    university_stats[univ] = {
                        'gre_v': [],
                        'gre_q': [],
                        'gre_a': [],
                        'cgpa': []
                    }
                
                try:
                    if 'greV' in row and row['greV']:
                        university_stats[univ]['gre_v'].append(float(row['greV']))
                    if 'greQ' in row and row['greQ']:
                        university_stats[univ]['gre_q'].append(float(row['greQ']))
                    if 'greA' in row and row['greA']:
                        university_stats[univ]['gre_a'].append(float(row['greA']))
                    if 'cgpa' in row and row['cgpa']:
                        university_stats[univ]['cgpa'].append(float(row['cgpa']))
                except (ValueError, KeyError):
                    continue
        
        # Create summary documents for each university
        for univ, stats in university_stats.items():
            text_parts = [f"Admission Statistics for {univ}:"]
            
            if stats['cgpa']:
                avg_gpa = np.mean(stats['cgpa'])
                text_parts.append(f"Average accepted GPA: {avg_gpa:.2f}")
            
            if stats['gre_v'] and stats['gre_q']:
                avg_gre_v = np.mean(stats['gre_v'])
                avg_gre_q = np.mean(stats['gre_q'])
                avg_total = avg_gre_v + avg_gre_q
                text_parts.append(f"Average GRE Verbal: {avg_gre_v:.0f}")
                text_parts.append(f"Average GRE Quant: {avg_gre_q:.0f}")
                text_parts.append(f"Average Total GRE: {avg_total:.0f}")
            
            if stats['gre_a']:
                avg_gre_a = np.mean(stats['gre_a'])
                text_parts.append(f"Average GRE Analytical: {avg_gre_a:.1f}")
            
            text_parts.append(f"Based on {len(stats['cgpa'])} admission records.")
            
            doc = {
                "id": f"stats_{univ.lower().replace(' ', '_')}",
                "text": ". ".join(text_parts),
                "source": f"Admissions Data: {univ}",
                "source_type": "statistics",
                "university": univ,
                "program": "",
                "country": "",
                "url": "",
                "program_id": ""
            }
            
            documents.append(doc)
        
        logger.info(f"✅ Loaded {len(documents)} graduate statistics documents")
        
    except Exception as e:
        logger.error(f"❌ Error loading graduate data: {e}")
    
    return documents


def load_faq_data() -> List[Dict[str, Any]]:
    """Load FAQ documents."""
    documents = []
    
    if not FAQ_CSV.exists():
        logger.warning(f"⚠️ FAQ CSV not found: {FAQ_CSV}")
        logger.info("💡 Creating sample FAQ file...")
        create_sample_faq()
    
    try:
        with open(FAQ_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, 1):
                question = row.get('question', '').strip()
                answer = row.get('answer', '').strip()
                category = row.get('category', 'General').strip()
                
                if not question or not answer:
                    continue
                
                text = f"Q: {question}\nA: {answer}"
                
                doc = {
                    "id": f"faq_{i}",
                    "text": text,
                    "source": f"FAQ: {category}",
                    "source_type": "faq",
                    "university": "",
                    "program": "",
                    "country": "",
                    "url": "",
                    "program_id": ""
                }
                
                documents.append(doc)
        
        logger.info(f"✅ Loaded {len(documents)} FAQ documents")
        
    except Exception as e:
        logger.error(f"❌ Error loading FAQ: {e}")
    
    return documents


def create_sample_faq():
    """Create sample FAQ CSV if it doesn't exist."""
    FAQ_CSV.parent.mkdir(parents=True, exist_ok=True)
    
    sample_faqs = [
        ("What GPA do I need for top universities?", "Top universities typically require a GPA of 3.5+ (on a 4.0 scale) or 8.5+ (on a 10.0 scale). However, GPA is just one factor - research experience, recommendation letters, and statement of purpose are also crucial.", "Admissions"),
        ("What is a good GRE score?", "For competitive programs, aim for 320+ (Verbal + Quantitative combined). Top tier universities often see average scores of 325+. The Analytical Writing score should be 4.0 or higher.", "Test Scores"),
        ("When should I start applying?", "Most graduate programs have deadlines between December and February for Fall admission. Start preparing 12-18 months in advance: take GRE, secure recommendations, and draft your SOP.", "Timeline"),
        ("How many universities should I apply to?", "We recommend applying to 6-10 universities with a mix of reach, target, and safety schools. This balances your chances while managing application costs and effort.", "Strategy"),
        ("What documents do I need?", "Typical requirements: Official transcripts, GRE scores, 3 recommendation letters, Statement of Purpose, Resume/CV, and English proficiency test (TOEFL/IELTS) if applicable.", "Documents"),
        ("How important is research experience?", "Very important for PhD and research-focused Master's programs. Aim for 1-2 years of research experience through internships, academic projects, or publications.", "Profile"),
        ("Can I get a scholarship?", "Many universities offer merit-based assistantships, fellowships, and scholarships. International students can get tuition waivers plus stipends through TA/RA positions. Apply early!", "Funding"),
        ("What about visa requirements?", "After admission, you'll apply for F-1 (USA) or equivalent student visa. You'll need: admission letter, I-20 form, financial proof, passport, and visa interview appointment.", "Visa"),
        ("How do I choose between universities?", "Consider: Program ranking, research fit, location, cost, funding opportunities, career outcomes, and faculty expertise. Visit campuses if possible or attend virtual events.", "Decision"),
        ("What if my GPA is low?", "A lower GPA can be offset by: strong GRE scores, excellent recommendations, relevant work/research experience, and a compelling SOP explaining your academic growth.", "Profile"),
        ("Are online programs respected?", "Accredited online Master's programs from reputable universities are increasingly respected, especially in fields like CS, Data Science, and Business. Check employer perceptions in your region.", "Programs"),
        ("How long does a Master's take?", "Most Master's programs are 1.5-2 years (3-4 semesters). Some accelerated programs can be completed in 1 year, while part-time programs may take 3+ years.", "Duration"),
        ("Can I work while studying?", "On F-1 visa in USA, you can work on-campus up to 20 hours/week during semesters. After first year, you may qualify for CPT (internships) and later OPT (post-graduation work).", "Work"),
        ("What is a Statement of Purpose?", "SOP is a 500-1000 word essay explaining your academic background, research interests, career goals, and why you're a good fit for the program. It's crucial for admission decisions.", "Documents"),
        ("How competitive is admission?", "Acceptance rates vary widely: Top 10 programs may have 5-15% acceptance rates, while mid-tier programs range from 20-40%. Your specific profile and program competitiveness matter.", "Admissions")
    ]
    
    with open(FAQ_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['question', 'answer', 'category'])
        for q, a, c in sample_faqs:
            writer.writerow([q, a, c])
    
    logger.info(f"✅ Created sample FAQ at {FAQ_CSV}")


def chunk_long_documents(documents: List[Dict[str, Any]], max_length: int = 500) -> List[Dict[str, Any]]:
    """Chunk documents that are too long."""
    chunked_docs = []
    
    for doc in documents:
        text = doc['text']
        
        if len(text) <= max_length:
            chunked_docs.append(doc)
            continue
        
        # Split into sentences
        sentences = text.replace('!', '.').replace('?', '.').split('.')
        current_chunk = []
        current_length = 0
        chunk_idx = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_length = len(sentence)
            
            if current_length + sentence_length > max_length and current_chunk:
                # Save current chunk
                chunk_text = '. '.join(current_chunk) + '.'
                chunk_doc = doc.copy()
                chunk_doc['id'] = f"{doc['id']}_chunk_{chunk_idx}"
                chunk_doc['text'] = chunk_text
                chunked_docs.append(chunk_doc)
                
                # Start new chunk
                current_chunk = [sentence]
                current_length = sentence_length
                chunk_idx += 1
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = '. '.join(current_chunk) + '.'
            chunk_doc = doc.copy()
            chunk_doc['id'] = f"{doc['id']}_chunk_{chunk_idx}"
            chunk_doc['text'] = chunk_text
            chunked_docs.append(chunk_doc)
    
    return chunked_docs


def build_index(force_local: bool = False):
    """Build FAISS index from all knowledge sources."""
    logger.info("=" * 70)
    logger.info("🏗️  BUILDING KNOWLEDGE BASE INDEX")
    logger.info("=" * 70)
    
    start_time = time.time()
    
    # Set environment for local mode if requested
    if force_local:
        import os
        if 'OPENAI_API_KEY' in os.environ:
            del os.environ['OPENAI_API_KEY']
        logger.info("🔧 Forced local mode (no OpenAI)")
    
    # Load all documents
    logger.info("\n📚 Loading knowledge sources...")
    all_documents = []
    
    programs = load_programs_data()
    all_documents.extend(programs)
    
    grad_stats = load_graduate_data()
    all_documents.extend(grad_stats)
    
    faqs = load_faq_data()
    all_documents.extend(faqs)
    
    if not all_documents:
        logger.error("❌ No documents loaded! Check data files.")
        return False
    
    logger.info(f"\n✅ Total documents loaded: {len(all_documents)}")
    
    # Chunk long documents
    logger.info("\n✂️  Chunking long documents...")
    chunked_documents = chunk_long_documents(all_documents, max_length=500)
    logger.info(f"✅ After chunking: {len(chunked_documents)} document chunks")
    
    # Generate embeddings
    logger.info("\n🧮 Generating embeddings...")
    logger.info("   This may take a few minutes...")
    
    try:
        from chatbot.embeddings import batch_embeddings, get_embedding_info
        
        texts = [doc['text'] for doc in chunked_documents]
        embeddings = batch_embeddings(texts, normalize=True)
        
        if embeddings.shape[0] != len(chunked_documents):
            logger.error(f"❌ Embedding count mismatch: {embeddings.shape[0]} != {len(chunked_documents)}")
            return False
        
        embed_info = get_embedding_info()
        logger.info(f"✅ Generated {len(embeddings)} embeddings")
        logger.info(f"   Backend: {embed_info['backend']}")
        logger.info(f"   Model: {embed_info['model']}")
        logger.info(f"   Dimension: {embed_info['dimension']}")
        
    except Exception as e:
        logger.error(f"❌ Error generating embeddings: {e}")
        return False
    
    # Build FAISS index
    logger.info("\n🔨 Building FAISS index...")
    
    try:
        import faiss
        
        dimension = embeddings.shape[1]
        
        # Use IndexFlatIP for inner product (cosine similarity with normalized vectors)
        index = faiss.IndexFlatIP(dimension)
        
        # Add vectors
        index.add(embeddings.astype('float32'))
        
        logger.info(f"✅ FAISS index created: {index.ntotal} vectors")
        
    except ImportError:
        logger.error("❌ faiss-cpu not installed! Run: pip install faiss-cpu")
        return False
    except Exception as e:
        logger.error(f"❌ Error building FAISS index: {e}")
        return False
    
    # Save index and metadata
    logger.info("\n💾 Saving index and metadata...")
    
    try:
        INDEX_DIR.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(index, str(FAISS_INDEX_PATH))
        logger.info(f"✅ FAISS index saved: {FAISS_INDEX_PATH}")
        
        # Save metadata
        metadata = [
            {
                "id": doc['id'],
                "text": doc['text'],
                "source": doc['source'],
                "source_type": doc['source_type'],
                "university": doc.get('university', ''),
                "program": doc.get('program', ''),
                "country": doc.get('country', ''),
                "url": doc.get('url', ''),
                "program_id": doc.get('program_id', '')
            }
            for doc in chunked_documents
        ]
        
        with open(METADATA_PATH, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Metadata saved: {METADATA_PATH}")
        
    except Exception as e:
        logger.error(f"❌ Error saving files: {e}")
        return False
    
    # Summary
    elapsed = time.time() - start_time
    logger.info("\n" + "=" * 70)
    logger.info("✅ KNOWLEDGE BASE BUILD COMPLETE!")
    logger.info("=" * 70)
    logger.info(f"⏱️  Time taken: {elapsed:.2f} seconds")
    logger.info(f"📊 Total vectors: {index.ntotal}")
    logger.info(f"📏 Dimension: {dimension}")
    logger.info(f"📁 Index location: {INDEX_DIR}")
    logger.info("\n🚀 You can now start the chatbot server:")
    logger.info("   uvicorn backend.main:app --reload --port 8000")
    logger.info("=" * 70)
    
    return True


def main():
    parser = argparse.ArgumentParser(description="Build knowledge base for chatbot")
    parser.add_argument('--build', action='store_true', help='Build index')
    parser.add_argument('--rebuild', action='store_true', help='Rebuild from scratch')
    parser.add_argument('--force-local', action='store_true', help='Force local embeddings (no OpenAI)')
    
    args = parser.parse_args()
    
    if args.rebuild:
        logger.info("🗑️  Rebuilding from scratch...")
        if FAISS_INDEX_PATH.exists():
            FAISS_INDEX_PATH.unlink()
        if METADATA_PATH.exists():
            METADATA_PATH.unlink()
    
    if args.build or args.rebuild:
        success = build_index(force_local=args.force_local)
        sys.exit(0 if success else 1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
