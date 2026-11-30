"""Linear regression: predict a number from inputs. The simplest model that learns.

    input -> weights -> output -> loss -> gradient -> optimizer -> updated weights
"""

import torch
from torch import nn

torch.manual_seed(0)

# --- the problem -------------------------------------------------------------
# Predict an exam score from hours studied. The "true" rule is score = 40 + 5 * hours,
# but the model does not know that. It only sees examples with noise.
hours = torch.rand(100, 1) * 10  # shape (100, 1): 100 samples, 1 feature
scores = 40 + 5 * hours + torch.randn(100, 1) * 3  # shape (100, 1): what we want to predict

# --- the model: output = input * weight + bias -------------------------------
model = nn.Linear(in_features=1, out_features=1)
print("before training:", model.weight.item(), model.bias.item())  # random start

# --- the pipeline, one step at a time ----------------------------------------
x = hours / 10  # scale inputs to 0-1: models train much better on small numbers
prediction = model(x)  # input -> weights -> output
loss = nn.MSELoss()(prediction, scores)  # output vs truth -> one number
loss.backward()  # loss -> gradient for every weight
print("gradient of weight:", model.weight.grad.item())
# A big loss and a gradient pointing the way: the optimizer will use it next.

# --- train: repeat the step many times ---------------------------------------
model = nn.Linear(1, 1)
loss_function = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.5)

for epoch in range(600):
    prediction = model(x)
    loss = loss_function(prediction, scores)
    optimizer.zero_grad()  # reset old gradients
    loss.backward()  # compute gradients
    optimizer.step()  # gradient -> optimizer -> updated weights
    if epoch % 100 == 0:
        print(f"epoch {epoch:3d} loss={loss.item():8.2f}")

# --- what did it learn? ------------------------------------------------------
learned_weight = model.weight.item() / 10  # undo the /10 scaling
learned_bias = model.bias.item()
print(f"learned: score = {learned_bias:.1f} + {learned_weight:.2f} * hours   (true: 40 + 5 * hours)")

# --- how good is it? R-squared: 1.0 = perfect, 0.0 = no better than the average
with torch.no_grad():
    predictions = model(x)
    residual = ((scores - predictions) ** 2).sum()
    total = ((scores - scores.mean()) ** 2).sum()
    print("R squared:", round((1 - residual / total).item(), 3))
    print("predict 6 hours:", round(model(torch.tensor([[0.6]])).item(), 1))

# --- several inputs: still linear, just more weights -------------------------
# price = w1 * size + w2 * rooms + bias
size = torch.rand(200, 1) * 100  # square meters
rooms = torch.randint(1, 6, (200, 1)).float()
price = 1000 * size + 5000 * rooms + 20000 + torch.randn(200, 1) * 5000
features = torch.cat([size / 100, rooms / 5], dim=1)  # shape (200, 2): scaled, side by side
targets = price / 100000  # scale the target too

model2 = nn.Linear(2, 1)  # 2 inputs -> 1 output: weight shape (1, 2)
optimizer2 = torch.optim.Adam(model2.parameters(), lr=0.05)
for _ in range(500):
    loss = nn.MSELoss()(model2(features), targets)
    optimizer2.zero_grad()
    loss.backward()
    optimizer2.step()
print("weights shape:", tuple(model2.weight.shape), "-> one weight per input feature")
w_size, w_rooms = model2.weight.squeeze().tolist()
# convert back to real units: undo the feature scaling and the target scaling
print(f"price per square meter: {w_size * 100000 / 100:.0f}   (true 1000)")
print(f"price per extra room:   {w_rooms * 100000 / 5:.0f}   (true 5000)")
# With features on the same scale, a larger weight means that feature matters more.

# Limits: a linear model can only draw straight lines (or flat planes).
# For curves, you need activation functions and hidden layers (neural_network.py).
