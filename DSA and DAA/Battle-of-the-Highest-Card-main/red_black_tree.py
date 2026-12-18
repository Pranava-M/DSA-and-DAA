# RED-BLACK TREE for efficient card sorting and searching
class RBNode:
    def __init__(self, card, color='RED'):
        self.card = card
        self.color = color
        self.left = None
        self.right = None
        self.parent = None

class RedBlackTree:
    def __init__(self):
        self.NIL = RBNode(None, 'BLACK')  # Sentinel node
        self.root = self.NIL
        self.size = 0
    
    def insert(self, card):
        """Insert card into Red-Black Tree - Time: O(log n), Space: O(1)"""
        new_node = RBNode(card)
        new_node.left = self.NIL
        new_node.right = self.NIL
        
        self._rb_insert(new_node)
        self.size += 1
    
    def _rb_insert(self, node):
        """Red-Black Tree insert helper - Time: O(log n), Space: O(1)"""
        y = None
        x = self.root
        
        # Find insertion position
        while x != self.NIL:
            y = x
            if node.card.numeric_value < x.card.numeric_value:
                x = x.left
            else:
                x = x.right
        
        node.parent = y
        
        if y is None:
            self.root = node
        elif node.card.numeric_value < y.card.numeric_value:
            y.left = node
        else:
            y.right = node
        
        # Fix Red-Black properties
        self._rb_insert_fixup(node)
    
    def _rb_insert_fixup(self, node):
        """Maintain Red-Black properties after insertion - Time: O(log n), Space: O(1)"""
        while node.parent and node.parent.color == 'RED':
            if node.parent == node.parent.parent.left:
                uncle = node.parent.parent.right
                if uncle.color == 'RED':
                    # Case 1: Uncle is RED
                    node.parent.color = 'BLACK'
                    uncle.color = 'BLACK'
                    node.parent.parent.color = 'RED'
                    node = node.parent.parent
                else:
                    if node == node.parent.right:
                        # Case 2: Node is right child
                        node = node.parent
                        self._left_rotate(node)
                    # Case 3: Node is left child
                    node.parent.color = 'BLACK'
                    node.parent.parent.color = 'RED'
                    self._right_rotate(node.parent.parent)
            else:
                uncle = node.parent.parent.left
                if uncle.color == 'RED':
                    node.parent.color = 'BLACK'
                    uncle.color = 'BLACK'
                    node.parent.parent.color = 'RED'
                    node = node.parent.parent
                else:
                    if node == node.parent.left:
                        node = node.parent
                        self._right_rotate(node)
                    node.parent.color = 'BLACK'
                    node.parent.parent.color = 'RED'
                    self._left_rotate(node.parent.parent)
            
            if node == self.root:
                break
        
        self.root.color = 'BLACK'
    
    def _left_rotate(self, x):
        """Left rotation - Time: O(1), Space: O(1)"""
        y = x.right
        x.right = y.left
        
        if y.left != self.NIL:
            y.left.parent = x
        
        y.parent = x.parent
        
        if x.parent is None:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        
        y.left = x
        x.parent = y
    
    def _right_rotate(self, x):
        """Right rotation - Time: O(1), Space: O(1)"""
        y = x.left
        x.left = y.right
        
        if y.right != self.NIL:
            y.right.parent = x
        
        y.parent = x.parent
        
        if x.parent is None:
            self.root = y
        elif x == x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        
        y.right = x
        x.parent = y
    
    def search_range(self, low, high):
        """Search cards in range [low, high] - Time: O(log n + k), Space: O(k)"""
        results = []
        self._search_range_helper(self.root, low, high, results)
        return results
    
    def _search_range_helper(self, node, low, high, results):
        """Helper for range search - Time: O(log n + k), Space: O(k)"""
        if node == self.NIL:
            return
        
        if low < node.card.numeric_value:
            self._search_range_helper(node.left, low, high, results)
        
        if low <= node.card.numeric_value <= high:
            results.append(node.card)
        
        if high > node.card.numeric_value:
            self._search_range_helper(node.right, low, high, results)
    
    def get_sorted_cards(self):
        """Get all cards in sorted order - Time: O(n), Space: O(n)"""
        cards = []
        self._inorder_traversal(self.root, cards)
        return cards
    
    def _inorder_traversal(self, node, cards):
        """Inorder traversal for sorted output - Time: O(n), Space: O(n)"""
        if node != self.NIL:
            self._inorder_traversal(node.left, cards)
            cards.append(node.card)
            self._inorder_traversal(node.right, cards)
    
    def find_min(self):
        """Find card with minimum value - Time: O(log n), Space: O(1)"""
        if self.root == self.NIL:
            return None
        current = self.root
        while current.left != self.NIL:
            current = current.left
        return current.card if current != self.NIL else None
    
    def find_max(self):
        """Find card with maximum value - Time: O(log n), Space: O(1)"""
        if self.root == self.NIL:
            return None
        current = self.root
        while current.right != self.NIL:
            current = current.right
        return current.card if current != self.NIL else None
    
    def get_tree_height(self):
        """Get height of Red-Black Tree - Time: O(n), Space: O(log n)"""
        return self._get_height(self.root)
    
    def _get_height(self, node):
        """Helper to calculate height"""
        if node == self.NIL:
            return 0
        return 1 + max(self._get_height(node.left), self._get_height(node.right))
    
    def clear(self):
        """Clear the tree - Time: O(1), Space: O(1)"""
        self.root = self.NIL
        self.size = 0
