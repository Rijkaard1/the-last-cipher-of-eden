using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Runs;
using Eden.Server.Domain;

namespace Eden.Server.Api.Services;

/// <summary>Mira's shop (section 11.3 of the server design).</summary>
public sealed class ShopService(DatabaseGate gate, PlayerService players)
{
    private ShopStore Store => new(gate.Require());

    public async Task<IReadOnlyList<ShopItemBody>> ListAsync(PlayerRow player) =>
        (await Store.ListAsync(player.Id)).Select(i => new ShopItemBody(i.Code, i.Kind, i.Name, i.Price, i.Owned, i.MaxCarry)).ToList();

    /// <summary>Buys one item. Returns the answer and whether it is new (201) or the same purchase again (200).</summary>
    public async Task<(PurchaseBody Body, bool Created)> BuyAsync(PlayerRow player, PurchaseRequest request)
    {
        var f = new Dictionary<string, string>();
        if (request.ClientId == Guid.Empty) f["clientId"] = "This field is required (the game makes it, so that a purchase sent twice counts once).";
        if (string.IsNullOrWhiteSpace(request.ItemCode)) f["itemCode"] = "This field is required.";
        if (f.Count > 0) throw ApiException.Validation("The request was refused.", f);

        var outcome = await Store.PurchaseAsync(player.Id, request.ClientId, request.ItemCode!.Trim().ToLowerInvariant());
        switch (outcome.Status)
        {
            case PurchaseStatus.UnknownItem: throw ApiException.NotFound("There is no item with this code.");
            case PurchaseStatus.NotForSale: throw Refused("not_for_sale", "This item is not for sale.");
            case PurchaseStatus.CarryLimit: throw Refused("carry_limit", "The player cannot carry more of this power-up.");
            case PurchaseStatus.AlreadyOwned: throw Refused("already_owned", "The player already owns this costume.");
            case PurchaseStatus.InsufficientCoins: throw Refused("insufficient_coins", "The player does not have enough coins.");
            case PurchaseStatus.ClientIdTaken: throw new ApiException(new(409, "purchase_id_taken", "A purchase with this id exists for another player."));
        }
        var body = new PurchaseBody(outcome.ItemCode, outcome.Quantity, outcome.Coins, outcome.NewAchievements.Select(a => new NewAchievementBody(a.Code, a.Name, a.CoinReward)).ToList());
        return (body, outcome.Status == PurchaseStatus.Bought);
    }

    /// <summary>Changes the costume that is worn: a costume that the player owns, or none.</summary>
    public async Task<MeBody> WearAsync(PlayerRow player, string? costumeCode)
    {
        switch (await Store.WearAsync(player.Id, string.IsNullOrWhiteSpace(costumeCode) ? null : costumeCode.Trim().ToLowerInvariant()))
        {
            case PurchaseStatus.UnknownItem: throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["costumeCode"] = "This is not the code of a costume." });
            case PurchaseStatus.NotOwned: throw Refused("not_owned", "The player does not own this costume.");
        }
        return await players.ReloadAsync(player.Id);
    }

    private static ApiException Refused(string code, string title) => new(new(422, code, title));
}
