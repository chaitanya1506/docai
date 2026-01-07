"""
Schema entity ID transformer for document transport.
"""

from typing import Dict, Any, List, Set
from .utils import print_success, print_warning, print_info


class TransformationError(Exception):
    """Raised when transformation fails."""
    pass


class SchemaEntityTransformer:
    """Transforms schema entity IDs between instances."""
    
    def __init__(self, source_entities: List[Dict[str, Any]], target_entities: List[Dict[str, Any]]):
        """
        Initialize transformer with schema entities from both instances.
        
        Args:
            source_entities: Schema entities from source instance (instance 1)
            target_entities: Schema entities from target instance (instance 2)
        """
        self.source_entities = source_entities
        self.target_entities = target_entities
        self.entity_mapping: Dict[str, str] = {}
        self.unmapped_entities: Set[str] = set()
        
        # Build mapping
        self._build_entity_mapping()
    
    def _build_entity_mapping(self) -> None:
        """
        Build mapping between source and target entity IDs based on name and type.
        Matches entities by their name and type attributes.
        Also builds parent_ID mapping based on the schema entity hierarchy.
        """
        print_info("Building schema entity mapping...")
        
        # Create lookup dictionary for target entities by (name, type)
        target_lookup: Dict[tuple, str] = {}
        for entity in self.target_entities:
            entity_id = entity.get("ID")
            name = entity.get("name", "")
            entity_type = entity.get("type", "")
            
            if entity_id and name:
                key = (name, entity_type)
                target_lookup[key] = entity_id
        
        # Map source entities to target entities
        for entity in self.source_entities:
            source_id = entity.get("ID")
            name = entity.get("name", "")
            entity_type = entity.get("type", "")
            
            if not source_id or not name:
                continue
            
            key = (name, entity_type)
            if key in target_lookup:
                target_id = target_lookup[key]
                self.entity_mapping[source_id] = target_id
            else:
                self.unmapped_entities.add(source_id)
                print_warning(f"No matching entity found for: name='{name}', type='{entity_type}' (ID: {source_id})")
        
        print_success(f"Built entity mapping: {len(self.entity_mapping)} entities mapped")
        
        if self.unmapped_entities:
            print_warning(f"{len(self.unmapped_entities)} entities could not be mapped")
        
        # Now also map parent_IDs from the schema entities
        # The parent_ID in schema entities references another schema entity's ID
        print_info("Mapping schema entity parent_IDs...")
        for source_entity in self.source_entities:
            source_parent_id = source_entity.get("parent_ID")
            if source_parent_id:
                # This parent_ID should also be in our entity mapping
                if source_parent_id not in self.entity_mapping:
                    print_warning(f"Parent ID {source_parent_id} not found in entity mapping")
    
    def get_mapping_summary(self) -> Dict[str, Any]:
        """
        Get summary of entity mapping.
        
        Returns:
            Dictionary with mapping statistics
        """
        return {
            "total_source_entities": len(self.source_entities),
            "total_target_entities": len(self.target_entities),
            "mapped_entities": len(self.entity_mapping),
            "unmapped_entities": len(self.unmapped_entities),
            "mapping": self.entity_mapping,
            "unmapped_entity_ids": list(self.unmapped_entities),
        }
