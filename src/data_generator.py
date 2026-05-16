import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_tickets(num_tickets=55000):
    print(f"Generating {num_tickets} synthetic support tickets...")
    
    # 1. Define Categories & Probabilities
    departments = ['Technical Support', 'Billing', 'Customer Service', 'Sales', 'Product Feedback']
    dept_weights = [0.4, 0.25, 0.2, 0.1, 0.05]
    
    priorities = ['Low', 'Medium', 'High', 'Critical']
    priority_weights = [0.4, 0.35, 0.15, 0.1]
    
    channels = ['Email', 'Phone', 'Chat', 'Web Portal']
    
    escalation_levels = ['Level 1', 'Level 2', 'Level 3']
    
    # Categories mapped roughly to departments
    categories = {
        'Technical Support': ['Software Bug', 'Hardware Issue', 'Login/Access', 'Integration', 'Performance'],
        'Billing': ['Invoice Query', 'Refund Request', 'Payment Failure', 'Subscription Update'],
        'Customer Service': ['Account Setup', 'General Inquiry', 'Policy Question', 'Complaint'],
        'Sales': ['Pricing', 'Demo Request', 'Upgrade', 'Enterprise Sales'],
        'Product Feedback': ['Feature Request', 'UX Feedback']
    }

    # 2. Time-Series Logic (Peak Months: Nov & Dec)
    # Generate dates over a 2-year period (e.g., Jan 2022 to Dec 2023)
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2023, 12, 31)
    
    dates = []
    current_date = start_date
    date_pool = []
    while current_date <= end_date:
        date_pool.append(current_date)
        current_date += timedelta(days=1)
        
    # Weight dates to have 40% higher volume in November and December
    date_weights = []
    for d in date_pool:
        if d.month in [11, 12]:
            date_weights.append(1.4)
        else:
            date_weights.append(1.0)
            
    # Normalize weights
    total_weight = sum(date_weights)
    date_weights = [w/total_weight for w in date_weights]
    
    selected_dates = np.random.choice(date_pool, size=num_tickets, p=date_weights)
    
    # Add random times to dates
    creation_times = [d + timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59)) for d in selected_dates]
    creation_times.sort() # Sort chronologically
    
    data = []
    
    # 3. Generate Records
    for i in range(num_tickets):
        ticket_id = f"TKT-{i+100000}"
        created_at = creation_times[i]
        
        dept = np.random.choice(departments, p=dept_weights)
        category = random.choice(categories[dept])
        priority = np.random.choice(priorities, p=priority_weights)
        channel = random.choice(channels)
        
        # Determine escalation (Bottleneck Logic)
        # Critical priority or specific categories (e.g., Integration, Bug) are more likely to escalate
        escalation_prob = 0.1
        if priority in ['High', 'Critical']:
            escalation_prob += 0.3
        if category in ['Software Bug', 'Integration', 'Payment Failure']:
            escalation_prob += 0.2
            
        is_escalated = random.random() < escalation_prob
        
        if is_escalated:
            level = random.choices(['Level 2', 'Level 3'], weights=[0.7, 0.3])[0]
        else:
            level = 'Level 1'
            
        # Determine Resolution Time (in hours)
        # Base time
        base_time = random.uniform(1, 24)
        
        # Modifiers based on priority
        if priority == 'Low': base_time += random.uniform(24, 72)
        elif priority == 'Medium': base_time += random.uniform(12, 48)
        elif priority == 'High': base_time += random.uniform(2, 24)
        elif priority == 'Critical': base_time = random.uniform(1, 12)
        
        # Escalation Bottleneck (Adds significant delay)
        if level == 'Level 2':
            base_time += random.uniform(48, 120) # Bottleneck!
        elif level == 'Level 3':
            base_time += random.uniform(120, 240) # Massive bottleneck!
            
        resolution_hours = round(base_time, 2)
        
        # Determine Status
        status_choices = ['Closed', 'Open', 'In Progress', 'Waiting on Customer']
        status_weights = [0.9, 0.05, 0.03, 0.02]
        
        status = np.random.choice(status_choices, p=status_weights)
        
        resolved_at = None
        if status == 'Closed':
            resolved_at = created_at + timedelta(hours=resolution_hours)
        else:
            resolution_hours = None # Still open
            
        # Agent assigned
        agent_id = f"AGT-{random.randint(100, 250)}"
        
        data.append({
            'ticket_id': ticket_id,
            'created_at': created_at,
            'resolved_at': resolved_at,
            'department': dept,
            'category': category,
            'priority': priority,
            'channel': channel,
            'escalation_level': level,
            'resolution_time_hours': resolution_hours,
            'status': status,
            'agent_id': agent_id
        })
        
    df = pd.DataFrame(data)
    
    # Save to CSV
    output_dir = 'data'
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'raw_tickets.csv')
    df.to_csv(output_path, index=False)
    
    print(f"Successfully generated {num_tickets} tickets and saved to {output_path}")
    
    # Print some quick stats
    print("\nQuick Stats:")
    print(f"Peak months volume vs others: \n{df['created_at'].dt.month.value_counts().sort_index()}")
    print(f"\nAverage Resolution Time by Escalation Level:\n{df.groupby('escalation_level')['resolution_time_hours'].mean()}")

if __name__ == "__main__":
    generate_tickets()
