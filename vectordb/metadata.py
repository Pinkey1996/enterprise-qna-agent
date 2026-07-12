from pathlib import Path


def enrich_metadata(documents):

    enriched_docs = []

    for doc in documents:

        file_name = Path(doc.metadata["source"]).name.lower()

        if "sales" in file_name:
            domain = "Sales"

        elif "marketing" in file_name:
            domain = "Marketing"

        elif "inventory" in file_name:
            domain = "Inventory"

        elif "pricing" in file_name:
            domain = "Pricing"

        elif "supply" in file_name:
            domain = "Supply Chain"

        else:
            domain = "General"

        doc.metadata.update(
            {
                "document_name": file_name,
                "business_domain": domain
            }
        )

        enriched_docs.append(doc)

    return enriched_docs