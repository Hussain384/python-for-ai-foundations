"""Binary classification: predict one of two classes (yes/no, spam/not spam).

    input -> weights -> logit -> sigmoid -> probability -> loss -> ... -> updated weights
"""

import torch
from torch import nn

torch.manual_seed(0)

# --- the problem -------------------------------------------------------------
# Two groups of points in 2D: class 0 around (-1, -1), class 1 around (+1, +1).
n = 100
class0 = torch.randn(n, 2) * 0.7 + torch.tensor([-1.0, -1.0])
class1 = torch.randn(n, 2) * 0.7 + torch.tensor([1.0, 1.0])
x = torch.cat([class0, class1])  # shape (200, 2)
y = torch.cat([torch.zeros(n), torch.ones(n)])  # shape (200,): the labels 0 or 1

# shuffle, then split 80% train / 20% validation
order = torch.randperm(len(x))
x, y = x[order], y[order]
x_train, y_train = x[:160], y[:160]
x_val, y_val = x[160:], y[160:]

# --- the model: a linear layer with ONE output --------------------------------
# The raw output is called a LOGIT: any number from -infinity to +infinity.
# sigmoid squeezes a logit into a probability between 0 and 1.
model = nn.Linear(2, 1)

logit = torch.tensor([2.0])
print("sigmoid(2.0) =", torch.sigmoid(logit).item())  # 0.88: "88% sure it is class 1"
print("sigmoid(0.0) =", torch.sigmoid(torch.tensor(0.0)).item())  # 0.5: "no idea"
print("sigmoid(-3.0) =", torch.sigmoid(torch.tensor(-3.0)).item())  # 0.05: "probably class 0"

# --- the loss: binary cross-entropy ------------------------------------------
# It punishes confident wrong answers hard and rewards confident right ones.
# BCEWithLogitsLoss expects LOGITS (it applies sigmoid inside, more stable).
loss_function = nn.BCEWithLogitsLoss()
print("right and confident:", loss_function(torch.tensor([4.0]), torch.tensor([1.0])).item())  # small
print("wrong and confident:", loss_function(torch.tensor([4.0]), torch.tensor([0.0])).item())  # big

# --- train -------------------------------------------------------------------
optimizer = torch.optim.Adam(model.parameters(), lr=0.1)

for epoch in range(100):
    logits = model(x_train).squeeze(1)  # (160, 1) -> (160,) to match y
    loss = loss_function(logits, y_train)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    if epoch % 25 == 0:
        print(f"epoch {epoch:3d} loss={loss.item():.3f}")

# --- predict: logit -> probability -> class ----------------------------------
with torch.no_grad():
    probabilities = torch.sigmoid(model(x_val).squeeze(1))
    predicted_class = (probabilities > 0.5).float()  # threshold at 0.5

accuracy = (predicted_class == y_val).float().mean()
print("validation accuracy:", round(accuracy.item(), 3))
print("first 5 probabilities:", [round(p, 2) for p in probabilities[:5].tolist()])
print("first 5 predictions: ", predicted_class[:5].tolist())
print("first 5 true labels: ", y_val[:5].tolist())

# --- the decision boundary ---------------------------------------------------
# The model says class 1 when  w1*x1 + w2*x2 + b > 0.  That is a straight line.
w1, w2 = model.weight.squeeze().tolist()
b = model.bias.item()
print(f"boundary: {w1:.2f}*x1 + {w2:.2f}*x2 + {b:.2f} = 0")

# --- classify a new point ----------------------------------------------------
with torch.no_grad():
    new_point = torch.tensor([[0.8, 1.2]])
    print("probability of class 1 at (0.8, 1.2):", round(torch.sigmoid(model(new_point)).item(), 3))

# --- multi-class preview -----------------------------------------------------
# More than 2 classes: output one logit per class, use CrossEntropyLoss
# (softmax inside), and pick the class with argmax. Same pipeline.

# Limit: one straight line can't separate every pattern. See neural_network.py.
